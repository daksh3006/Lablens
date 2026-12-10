import base64
import io
import os
import re
import shutil
from dataclasses import dataclass
from pathlib import Path

import pdfplumber

from app.core.config import Settings
from app.core.logging import logger


class OCRUnavailableError(RuntimeError):
    """Raised when a scanned document requires OCR but no OCR engine is ready."""


@dataclass
class OCRResult:
    text: str
    engine_used: str
    page_count: int


def _extract_digital_pdf(file_bytes: bytes) -> tuple[str, int]:
    """Extract tables and text from a digital PDF using pdfplumber."""
    lines: list[str] = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        page_count = len(pdf.pages)
        for page in pdf.pages:
            tables = page.extract_tables() or []
            for table in tables:
                for row in table:
                    cleaned = [
                        (cell or "").replace("\n", " ").strip()
                        for cell in row
                    ]
                    if any(cleaned):
                        lines.append(" | ".join(cleaned))
            raw_text = page.extract_text() or ""
            if raw_text.strip():
                lines.append(raw_text)
    return "\n".join(lines).strip(), page_count


def _rasterize_pdf_pages(file_bytes: bytes) -> list[bytes]:
    """Render PDF pages to PNG bytes for scanned-PDF OCR."""
    import fitz  # pymupdf

    images: list[bytes] = []
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    try:
        for page in doc:
            pix = page.get_pixmap(dpi=160)
            images.append(pix.tobytes("png"))
    finally:
        doc.close()
    return images


def _extract_with_textract(image_bytes_list: list[bytes], settings: Settings) -> str:
    """Use AWS Textract TABLES API for high-accuracy lab table extraction."""
    import boto3

    client = boto3.client(
        "textract",
        region_name=settings.aws_region,
        aws_access_key_id=settings.aws_access_key_id,
        aws_secret_access_key=settings.aws_secret_access_key,
    )

    all_lines: list[str] = []
    for img_bytes in image_bytes_list:
        response = client.analyze_document(
            Document={"Bytes": img_bytes},
            FeatureTypes=["TABLES"],
        )
        blocks = {b["Id"]: b for b in response.get("Blocks", [])}

        # Reconstruct table rows cleanly so parser preserves columns
        table_rows: dict[tuple[str, int], dict[int, str]] = {}
        for block in blocks.values():
            if block.get("BlockType") == "TABLE":
                table_id = block["Id"]
                for rel in block.get("Relationships", []):
                    if rel.get("Type") == "CHILD":
                        for cell_id in rel.get("Ids", []):
                            cell = blocks.get(cell_id)
                            if not cell or cell.get("BlockType") != "CELL":
                                continue
                            r_idx = cell.get("RowIndex", 0)
                            c_idx = cell.get("ColumnIndex", 0)
                            words = []
                            for c_rel in cell.get("Relationships", []):
                                if c_rel.get("Type") == "CHILD":
                                    for w_id in c_rel.get("Ids", []):
                                        w = blocks.get(w_id)
                                        if w and w.get("BlockType") == "WORD":
                                            words.append(w.get("Text", ""))
                            table_rows.setdefault((table_id, r_idx), {})[c_idx] = " ".join(words).strip()

        for (_, _), cols in sorted(table_rows.items(), key=lambda x: x[0]):
            ordered = [cols[k] for k in sorted(cols.keys())]
            if any(ordered):
                all_lines.append(" | ".join(ordered))

        # Also include standalone LINE blocks for non-tabular headers/notes
        for block in blocks.values():
            if block.get("BlockType") == "LINE" and block.get("Text"):
                all_lines.append(block["Text"])

    return "\n".join(all_lines).strip()


def _extract_with_document_ai(image_bytes_list: list[bytes], settings: Settings) -> str:
    """Use Google Cloud Document AI for structured lab document OCR."""
    from google.api_core.client_options import ClientOptions
    from google.cloud import documentai

    opts = ClientOptions(
        api_endpoint=f"{settings.document_ai_location}-documentai.googleapis.com"
    )
    client = documentai.DocumentProcessorServiceClient(client_options=opts)
    name = client.processor_path(
        settings.google_cloud_project,
        settings.document_ai_location,
        settings.document_ai_processor_id,
    )

    texts: list[str] = []
    for img_bytes in image_bytes_list:
        raw_doc = documentai.RawDocument(content=img_bytes, mime_type="image/png")
        request = documentai.ProcessRequest(name=name, raw_document=raw_doc)
        result = client.process_document(request=request)
        if result.document.text:
            texts.append(result.document.text)
    return "\n".join(texts).strip()


def _find_tesseract_cmd() -> str | None:
    """Locate tesseract binary on PATH or common Windows install locations."""
    if found := shutil.which("tesseract"):
        return found
    candidates = [
        Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe"),
        Path(r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"),
    ]
    if local_app := os.environ.get("LOCALAPPDATA"):
        candidates.append(Path(local_app) / "Programs" / "Tesseract-OCR" / "tesseract.exe")
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    return None


def _preprocess_for_ocr(img):
    """Correct EXIF orientation, normalize size for low-memory Tesseract, and boost contrast."""
    from PIL import Image, ImageEnhance, ImageOps

    oriented = ImageOps.exif_transpose(img)
    gray = ImageOps.grayscale(oriented)
    if gray.width < 1000:
        gray = gray.resize(
            (gray.width * 2, gray.height * 2),
            Image.Resampling.LANCZOS,
        )
    elif max(gray.width, gray.height) > 2000:
        gray.thumbnail((2000, 2000), Image.Resampling.LANCZOS)
    gray = ImageEnhance.Contrast(gray).enhance(1.6)
    return gray


def _encode_image_for_vision(img_bytes: bytes) -> tuple[str, str]:
    """Normalize orientation, resize oversized images, and encode under Groq Vision size limits."""
    from PIL import Image, ImageOps

    img = ImageOps.exif_transpose(Image.open(io.BytesIO(img_bytes))).convert("RGB")
    max_dim = 2000
    if max(img.width, img.height) > max_dim:
        img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    mime = "image/png"
    if buf.tell() > 2_500_000:
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=88, optimize=True)
        mime = "image/jpeg"
    return mime, base64.b64encode(buf.getvalue()).decode("ascii")


def _extract_with_groq_vision(image_bytes_list: list[bytes], settings: Settings) -> str:
    """Use Groq Vision strictly for verbatim lab table transcription (never range flagging)."""
    from groq import Groq

    client = Groq(
        api_key=settings.groq_api_key,
        timeout=settings.groq_timeout_seconds,
    )
    prompt = (
        "Transcribe ONLY the laboratory test rows from this image verbatim.\n"
        "Output one row per line in the exact format:\n"
        "Test Name | Result | Normal Range | Units\n"
        "Rules:\n"
        "- Include EVERY test row on the page.\n"
        "- Copy test names, numbers, decimal points, ranges, and units exactly as printed.\n"
        "- Omit patient name, patient ID, DOB, age, sex, doctor name, and hospital header.\n"
        "- Do NOT add any commentary, interpretation, or high/low labels."
    )

    pages: list[str] = []
    for img_bytes in image_bytes_list:
        mime, b64 = _encode_image_for_vision(img_bytes)

        resp = client.chat.completions.create(
            model=settings.groq_vision_model,
            temperature=0.0,
            max_tokens=1800,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:{mime};base64,{b64}"},
                        },
                    ],
                }
            ],
        )
        content = (resp.choices[0].message.content or "").strip()
        content = re.sub(r"<think>.*?</think>", "", content, flags=re.DOTALL).strip()
        if content:
            pages.append(content)
    return "\n".join(pages).strip()


def _extract_with_tesseract(image_bytes_list: list[bytes]) -> str:
    """Use local Tesseract OCR with upscaling/contrast preprocessing."""
    tesseract_cmd = _find_tesseract_cmd()
    if not tesseract_cmd:
        raise OCRUnavailableError(
            "Tesseract binary was not found on PATH. Install Tesseract OCR or configure AWS Textract / Google Document AI."
        )
    import pytesseract
    from PIL import Image

    pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
    os.environ.setdefault("OMP_THREAD_LIMIT", "1")
    texts: list[str] = []
    for img_bytes in image_bytes_list:
        img = Image.open(io.BytesIO(img_bytes))
        processed = _preprocess_for_ocr(img)
        texts.append(pytesseract.image_to_string(processed, config="--oem 1 --psm 6"))
    return "\n".join(texts).strip()


def _select_ocr_provider(settings: Settings) -> str:
    if settings.ocr_provider != "auto":
        return settings.ocr_provider
    if settings.aws_access_key_id and settings.aws_secret_access_key:
        return "textract"
    if settings.google_cloud_project and settings.document_ai_processor_id:
        return "documentai"
    if settings.groq_api_key:
        return "groq_vision"
    if _find_tesseract_cmd():
        return "tesseract"
    raise OCRUnavailableError(
        "This file looks like a scanned PDF or image, and no OCR engine is configured. "
        "Configure AWS Textract (recommended for lab tables), Google Document AI, Groq Vision, or install Tesseract locally."
    )


def extract_report_text(
    file_bytes: bytes,
    content_type: str,
    filename: str,
    settings: Settings,
) -> OCRResult:
    """Extract text from a digital PDF, scanned PDF, or image file."""
    lower_name = (filename or "").lower()
    is_pdf = content_type == "application/pdf" or lower_name.endswith(".pdf")

    if is_pdf:
        digital_text, page_count = _extract_digital_pdf(file_bytes)
        if len(digital_text) >= 40:
            logger.info("Extracted digital PDF text (%s pages)", page_count)
            return OCRResult(
                text=digital_text,
                engine_used="pdfplumber_digital",
                page_count=page_count,
            )
        images = _rasterize_pdf_pages(file_bytes)
    else:
        page_count = 1
        images = [file_bytes]

    provider = _select_ocr_provider(settings)
    logger.info("Running OCR via provider=%s on %s page(s)", provider, page_count)

    if provider == "textract":
        text = _extract_with_textract(images, settings)
        return OCRResult(text=text, engine_used="aws_textract", page_count=page_count)
    if provider == "documentai":
        text = _extract_with_document_ai(images, settings)
        return OCRResult(text=text, engine_used="google_document_ai", page_count=page_count)
    if provider == "groq_vision":
        try:
            text = _extract_with_groq_vision(images, settings)
            if text:
                return OCRResult(text=text, engine_used="groq_vision_ocr", page_count=page_count)
            logger.warning("Groq Vision OCR returned empty text; falling back if Tesseract is available")
        except Exception as exc:
            logger.warning("Groq Vision OCR failed (%s); falling back if Tesseract is available", type(exc).__name__)
            if not _find_tesseract_cmd():
                raise
        if _find_tesseract_cmd():
            text = _extract_with_tesseract(images)
            return OCRResult(text=text, engine_used="tesseract_local", page_count=page_count)
        raise OCRUnavailableError(
            "Groq Vision OCR returned no text and Tesseract is not installed."
        )
    if provider == "tesseract":
        text = _extract_with_tesseract(images)
        return OCRResult(text=text, engine_used="tesseract_local", page_count=page_count)

    raise OCRUnavailableError(f"Unsupported OCR provider: {provider}")
