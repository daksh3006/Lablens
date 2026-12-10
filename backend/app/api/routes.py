import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, File, Form, Header, HTTPException, Query, UploadFile
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.logging import logger
from app.db.database import get_db_session
from app.db.models import EphemeralReportRow
from app.models.schemas import (
    ComparisonResponse,
    DeleteReceipt,
    ExplanationOutput,
    ParsedBiomarker,
    ReportAnalysisResponse,
    TextAnalysisRequest,
    TranslateReportRequest,
)
from app.services.comparison import compare_biomarker_lists
from app.services.explainer import (
    build_partial_extraction_explanation,
    generate_hybrid_explanation,
    translate_comparison_summary,
)
from app.services.knowledge_base import load_knowledge_base
from app.services.ocr import OCRResult, OCRUnavailableError, extract_report_text
from app.services.parser import (
    count_candidate_lab_rows,
    merge_dual_ocr_results,
    parse_lab_report,
    redact_pii_lines,
)
from app.services.storage import LocalEphemeralStorage, build_storage

router = APIRouter(prefix="/api", tags=["lablens"])

_DEMO_REPORT_TEXT = """
Hemoglobin | 11.4 | g/dL | 12.0 - 15.5
White Blood Cell Count (WBC) | 6.8 | 10^3/uL | 4.0 - 11.0
Platelet Count | 245 | 10^3/uL | 150 - 400
Glucose | 112 | mg/dL | 70 - 99
HbA1c | 5.9 | % | 4.0 - 5.6
Creatinine | 0.88 | mg/dL | 0.60 - 1.20
ALT (SGPT) | 34 | U/L | 7 - 55
Total Cholesterol | 186 | mg/dL | < 200
LDL Cholesterol | 118 | mg/dL | < 100
HDL Cholesterol | 52 | mg/dL | > 40
TSH | 2.3 | mIU/L | 0.4 - 4.0
Vitamin D (25-OH) | 22 | ng/mL | 30 - 100
""".strip()

_ALLOWED_MIME = {
    "application/pdf",
    "image/png",
    "image/jpeg",
    "image/jpg",
    "image/webp",
    "image/tiff",
}


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _counts_for(biomarkers: list[ParsedBiomarker]) -> dict[str, int]:
    return {
        "total": len(biomarkers),
        "within": sum(1 for b in biomarkers if b.flag == "within"),
        "below": sum(1 for b in biomarkers if b.flag == "below"),
        "above": sum(1 for b in biomarkers if b.flag == "above"),
        "unknown": sum(1 for b in biomarkers if b.flag == "unknown"),
        "verify": sum(1 for b in biomarkers if b.flag == "verify"),
    }


def _privacy_metadata(settings: Settings, expires_at: datetime) -> dict[str, str | bool | int]:
    return {
        "session_only_mode": True,
        "auto_purge_hours": settings.auto_purge_hours,
        "expires_at": expires_at.isoformat(),
        "llm_vendor": "Groq (no-training API policy; ZDR toggle supported in Groq Console)",
        "ocr_mode": settings.ocr_provider,
        "third_party_analytics": False,
        "contact_email": settings.privacy_contact_email,
    }


async def purge_expired_reports(db: AsyncSession, settings: Settings) -> int:
    """Delete expired ephemeral reports from DB and object storage."""
    now = datetime.now(timezone.utc)
    stmt = select(EphemeralReportRow).where(EphemeralReportRow.expires_at < now)
    expired = (await db.execute(stmt)).scalars().all()
    if not expired:
        return 0

    storage = build_storage(settings)
    count = 0
    for row in expired:
        if row.storage_key:
            try:
                await storage.delete_object(row.storage_key)
            except Exception:
                logger.warning("Failed to delete expired object for report_id=%s", row.report_id)
        await db.delete(row)
        count += 1
    await db.commit()
    if isinstance(storage, LocalEphemeralStorage):
        storage.purge_older_than(settings.auto_purge_hours)
    return count


def _parse_with_optional_dual(
    raw_text: str,
    secondary_raw_text: str | None,
    alias_index: dict,
):
    cleaned_primary = redact_pii_lines(raw_text)
    primary_rows = parse_lab_report(cleaned_primary, alias_index)
    if secondary_raw_text and secondary_raw_text.strip():
        cleaned_secondary = redact_pii_lines(secondary_raw_text)
        secondary_rows = parse_lab_report(cleaned_secondary, alias_index)
        if secondary_rows:
            return cleaned_primary, merge_dual_ocr_results(primary_rows, secondary_rows)
    return cleaned_primary, primary_rows


async def _run_pipeline_and_store(
    raw_text: str,
    ocr_engine_used: str,
    storage_key: str | None,
    session_token: str | None,
    is_demo: bool,
    db: AsyncSession,
    settings: Settings,
    language: str = "en",
    secondary_raw_text: str | None = None,
) -> ReportAnalysisResponse:
    await purge_expired_reports(db, settings)

    _, alias_index = load_knowledge_base()
    cleaned_text, biomarkers = _parse_with_optional_dual(
        raw_text, secondary_raw_text, alias_index
    )
    candidate_count = count_candidate_lab_rows(cleaned_text)
    extraction_warning: str | None = None
    if not is_demo and candidate_count > len(biomarkers):
        extraction_warning = (
            f"Some rows could not be read ({len(biomarkers)} of {candidate_count} detected rows parsed). "
            "Please double-check every row against your original printed report."
        )
        explanation = build_partial_extraction_explanation(
            len(biomarkers), candidate_count, language=language
        )
    else:
        explanation = await generate_hybrid_explanation(biomarkers, settings, language=language)

    report_id = f"rep_{secrets.token_urlsafe(12)}"
    active_token = session_token or secrets.token_urlsafe(24)
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(hours=settings.auto_purge_hours)

    row = EphemeralReportRow(
        report_id=report_id,
        session_token_hash=_hash_token(active_token),
        storage_key=storage_key,
        ocr_engine_used=ocr_engine_used,
        is_demo=is_demo,
        biomarkers_json=[b.model_dump(mode="json") for b in biomarkers],
        explanation_json=explanation.model_dump(mode="json"),
        created_at=now,
        expires_at=expires_at,
    )
    db.add(row)
    await db.commit()

    return ReportAnalysisResponse(
        report_id=report_id,
        session_token=active_token,
        created_at=now,
        expires_at=expires_at,
        ocr_engine_used=ocr_engine_used,
        language=explanation.language,
        is_demo=is_demo,
        counts=_counts_for(biomarkers),
        biomarkers=biomarkers,
        explanation=explanation,
        extraction_warning=extraction_warning,
        candidate_row_count=candidate_count,
        privacy=_privacy_metadata(settings, expires_at),
    )


@router.get("/health")
async def health_check(settings: Settings = Depends(get_settings)) -> dict:
    """Return service health and active configuration status."""
    return {
        "status": "ok",
        "service": settings.app_name,
        "build": "dual-ocr-v6",
        "groq_configured": bool(settings.groq_api_key),
        "ocr_provider": settings.ocr_provider,
        "storage_backend": settings.storage_backend,
        "auto_purge_hours": settings.auto_purge_hours,
    }


@router.get("/privacy")
async def privacy_overview(settings: Settings = Depends(get_settings)) -> dict:
    """Return privacy, retention, and vendor data-handling disclosures."""
    return {
        "session_only_default": True,
        "auto_purge_hours": settings.auto_purge_hours,
        "third_party_analytics_on_report_pages": False,
        "pii_in_logs": False,
        "llm_provider": "Groq",
        "llm_zdr_note": (
            "Groq does not train on API inputs/outputs. Enable Zero Data Retention (ZDR) in Groq Console -> Data Controls "
            "before sending real patient reports."
        ),
        "recommended_ocr": "AWS Textract (TABLES) or Google Document AI under zero-retention/BAA/DPA, or local Tesseract.",
        "compliance_notes": [
            "India DPDP Act 2023: explicit purpose limitation, minimal retention, instant user-initiated hard deletion.",
            "EU GDPR: data minimization, short TTL auto-purge, right to erasure ('Delete my data now').",
            "US HIPAA: requires BAA with cloud/OCR/LLM providers and region-pinned encrypted storage before clinical deployment.",
        ],
        "contact_email": settings.privacy_contact_email,
    }


@router.post("/reports/demo", response_model=ReportAnalysisResponse)
async def analyze_demo_report(
    language: str = Query(default="en"),
    x_session_token: str | None = Header(default=None),
    db: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> ReportAnalysisResponse:
    """Run the full deterministic + hybrid explanation pipeline on a realistic sample lab panel."""
    return await _run_pipeline_and_store(
        raw_text=_DEMO_REPORT_TEXT,
        ocr_engine_used="sample_panel",
        storage_key=None,
        session_token=x_session_token,
        is_demo=True,
        db=db,
        settings=settings,
        language=language,
    )


@router.post("/reports/analyze-text", response_model=ReportAnalysisResponse)
async def analyze_pasted_text(
    payload: TextAnalysisRequest,
    x_session_token: str | None = Header(default=None),
    db: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> ReportAnalysisResponse:
    """Analyze pasted lab report text without storing any uploaded file."""
    return await _run_pipeline_and_store(
        raw_text=payload.report_text,
        ocr_engine_used="direct_text_input",
        storage_key=None,
        session_token=x_session_token or payload.session_token,
        is_demo=False,
        db=db,
        settings=settings,
        language=payload.language,
    )


async def _validate_and_extract_upload(
    file: UploadFile,
    settings: Settings,
) -> tuple[bytes, str, str, OCRResult]:
    content_type = (file.content_type or "").lower()
    filename = file.filename or "report"
    if content_type and content_type not in _ALLOWED_MIME and not filename.lower().endswith(
        (".pdf", ".png", ".jpg", ".jpeg", ".webp", ".tiff")
    ):
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Please upload a PDF, PNG, JPG, WEBP, or TIFF lab report.",
        )

    file_bytes = await file.read()
    max_bytes = settings.max_upload_mb * 1024 * 1024
    if not file_bytes or len(file_bytes) > max_bytes:
        raise HTTPException(
            status_code=400,
            detail=f"File must be non-empty and smaller than {settings.max_upload_mb} MB.",
        )

    try:
        ocr_res = await run_in_threadpool(
            extract_report_text, file_bytes, content_type, filename, settings
        )
    except OCRUnavailableError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        logger.warning("Extraction failed (%s)", type(exc).__name__)
        raise HTTPException(
            status_code=422,
            detail="Could not extract readable text from this file. Try a clearer image or digital PDF.",
        ) from exc

    return file_bytes, content_type, filename, ocr_res


@router.post("/reports/analyze", response_model=ReportAnalysisResponse)
async def analyze_uploaded_report(
    file: UploadFile = File(...),
    language: str = Form(default="en"),
    x_session_token: str | None = Header(default=None),
    db: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> ReportAnalysisResponse:
    """Upload a PDF or image lab report, store ephemerally, extract, flag deterministically, and explain safely."""
    file_bytes, content_type, filename, ocr_res = (
        await _validate_and_extract_upload(file, settings)
    )

    storage = build_storage(settings)
    expires_at = datetime.now(timezone.utc) + timedelta(hours=settings.auto_purge_hours)
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else "bin"
    storage_key = f"ephemeral/{secrets.token_urlsafe(16)}.{ext}"
    await storage.put_bytes(storage_key, file_bytes, content_type or "application/octet-stream", expires_at)

    return await _run_pipeline_and_store(
        raw_text=ocr_res.text,
        secondary_raw_text=ocr_res.secondary_text,
        ocr_engine_used=ocr_res.engine_used,
        storage_key=storage_key,
        session_token=x_session_token,
        is_demo=False,
        db=db,
        settings=settings,
        language=language,
    )


_DEMO_OLDER_COMPARE = """
Hemoglobin | 10.8 | g/dL | 12.0 - 15.5
WBC | 7.1 | 10^3/uL | 4.0 - 11.0
Glucose | 118 | mg/dL | 70 - 99
HbA1c | 6.1 | % | 4.0 - 5.6
LDL Cholesterol | 132 | mg/dL | < 100
Vitamin D (25-OH) | 18 | ng/mL | 30 - 100
""".strip()

_DEMO_NEWER_COMPARE = """
Hemoglobin | 12.1 | g/dL | 12.0 - 15.5
WBC | 6.8 | 10^3/uL | 4.0 - 11.0
Glucose | 104 | mg/dL | 70 - 99
HbA1c | 5.7 | % | 4.0 - 5.6
LDL Cholesterol | 110 | mg/dL | < 100
Vitamin D (25-OH) | 31 | ng/mL | 30 - 100
""".strip()


@router.post("/reports/compare", response_model=ComparisonResponse)
async def compare_two_reports(
    file_a: UploadFile | None = File(default=None),
    file_b: UploadFile | None = File(default=None),
    text_a: str | None = Form(default=None),
    text_b: str | None = Form(default=None),
    older_label: str = Form(default="Earlier Report"),
    newer_label: str = Form(default="Recent Report"),
    language: str = Form(default="en"),
    use_demo: bool = Form(default=False),
    settings: Settings = Depends(get_settings),
) -> ComparisonResponse:
    """Compare two lab reports from different dates where test names and units match."""
    _, alias_index = load_knowledge_base()
    if use_demo:
        raw_a = _DEMO_OLDER_COMPARE
        raw_b = _DEMO_NEWER_COMPARE
        older_label = older_label or "3 Months Ago"
        newer_label = newer_label or "Today"
        older_items = parse_lab_report(redact_pii_lines(raw_a), alias_index)
        newer_items = parse_lab_report(redact_pii_lines(raw_b), alias_index)
    else:
        if file_a is not None:
            _, _, _, ocr_a = await _validate_and_extract_upload(file_a, settings)
            _, older_items = _parse_with_optional_dual(ocr_a.text, ocr_a.secondary_text, alias_index)
        elif text_a and text_a.strip():
            older_items = parse_lab_report(redact_pii_lines(text_a), alias_index)
        else:
            raise HTTPException(status_code=400, detail="Please provide the earlier report (file or text).")

        if file_b is not None:
            _, _, _, ocr_b = await _validate_and_extract_upload(file_b, settings)
            _, newer_items = _parse_with_optional_dual(ocr_b.text, ocr_b.secondary_text, alias_index)
        elif text_b and text_b.strip():
            newer_items = parse_lab_report(redact_pii_lines(text_b), alias_index)
        else:
            raise HTTPException(status_code=400, detail="Please provide the newer report (file or text).")

    comp = compare_biomarker_lists(
        older=older_items,
        newer=newer_items,
        older_label=older_label.strip() or "Earlier Report",
        newer_label=newer_label.strip() or "Recent Report",
        language=language,
    )
    if language != "en":
        comp.summary, comp.questions_for_doctor = await translate_comparison_summary(
            comp.summary, comp.questions_for_doctor, settings, language
        )
    return comp


@router.post("/reports/{report_id}/translate", response_model=ReportAnalysisResponse)
async def translate_existing_report(
    report_id: str,
    payload: TranslateReportRequest,
    x_session_token: str = Header(...),
    db: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> ReportAnalysisResponse:
    """Re-generate the guarded summary, questions, and curated meanings in another language."""
    row = await db.get(EphemeralReportRow, report_id)
    if not row:
        raise HTTPException(status_code=404, detail="Report not found or already deleted.")

    now = datetime.now(timezone.utc)
    exp = row.expires_at if row.expires_at.tzinfo else row.expires_at.replace(tzinfo=timezone.utc)
    if exp < now:
        await purge_expired_reports(db, settings)
        raise HTTPException(status_code=404, detail="Report expired and was auto-purged.")

    if not hmac.compare_digest(row.session_token_hash, _hash_token(x_session_token)):
        raise HTTPException(status_code=403, detail="Invalid session token.")

    biomarkers = [ParsedBiomarker.model_validate(b) for b in row.biomarkers_json]
    explanation = await generate_hybrid_explanation(
        biomarkers, settings, language=payload.language
    )
    row.biomarkers_json = [b.model_dump(mode="json") for b in biomarkers]
    row.explanation_json = explanation.model_dump(mode="json")
    await db.commit()

    created = row.created_at if row.created_at.tzinfo else row.created_at.replace(tzinfo=timezone.utc)
    return ReportAnalysisResponse(
        report_id=row.report_id,
        session_token=x_session_token,
        created_at=created,
        expires_at=exp,
        ocr_engine_used=row.ocr_engine_used,
        language=explanation.language,
        is_demo=row.is_demo,
        counts=_counts_for(biomarkers),
        biomarkers=biomarkers,
        explanation=explanation,
        privacy=_privacy_metadata(settings, exp),
    )


@router.get("/reports/{report_id}", response_model=ReportAnalysisResponse)
async def get_ephemeral_report(
    report_id: str,
    x_session_token: str = Header(...),
    db: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> ReportAnalysisResponse:
    """Retrieve an active session report if not expired and token matches."""
    row = await db.get(EphemeralReportRow, report_id)
    if not row:
        raise HTTPException(status_code=404, detail="Report not found or already deleted.")

    now = datetime.now(timezone.utc)
    exp = row.expires_at if row.expires_at.tzinfo else row.expires_at.replace(tzinfo=timezone.utc)
    if exp < now:
        await purge_expired_reports(db, settings)
        raise HTTPException(status_code=404, detail="Report expired and was auto-purged.")

    if not hmac.compare_digest(row.session_token_hash, _hash_token(x_session_token)):
        raise HTTPException(status_code=403, detail="Invalid session token.")

    biomarkers = [ParsedBiomarker.model_validate(b) for b in row.biomarkers_json]
    explanation = ExplanationOutput.model_validate(row.explanation_json)
    created = row.created_at if row.created_at.tzinfo else row.created_at.replace(tzinfo=timezone.utc)

    return ReportAnalysisResponse(
        report_id=row.report_id,
        session_token=x_session_token,
        created_at=created,
        expires_at=exp,
        ocr_engine_used=row.ocr_engine_used,
        language=explanation.language,
        is_demo=row.is_demo,
        counts=_counts_for(biomarkers),
        biomarkers=biomarkers,
        explanation=explanation,
        privacy=_privacy_metadata(settings, exp),
    )


@router.delete("/reports/{report_id}", response_model=DeleteReceipt)
async def delete_report_now(
    report_id: str,
    x_session_token: str = Header(...),
    db: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> DeleteReceipt:
    """Hard-delete uploaded file and parsed results immediately ('Delete my data now')."""
    row = await db.get(EphemeralReportRow, report_id)
    if not row:
        raise HTTPException(status_code=404, detail="Report not found or already deleted.")

    if not hmac.compare_digest(row.session_token_hash, _hash_token(x_session_token)):
        raise HTTPException(status_code=403, detail="Invalid session token.")

    storage_purged = True
    if row.storage_key:
        storage = build_storage(settings)
        storage_purged = await storage.delete_object(row.storage_key)

    await db.delete(row)
    await db.commit()
    logger.info("Hard-deleted ephemeral report_id=%s", report_id)

    return DeleteReceipt(
        report_id=report_id,
        deleted=True,
        storage_purged=storage_purged,
        database_purged=True,
        deleted_at=datetime.now(timezone.utc),
        message="Your uploaded file and parsed lab results have been permanently deleted.",
    )
