import base64
import io
import json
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
    """Extracted document text along with engine metadata."""

    text: str
    engine_used: str
    page_count: int
    secondary_text: str | None = None


def _group_tokens_into_rows(
    tokens: list[tuple[float, float, float, str]],
    y_tol: float,
    gap_threshold: float,
) -> list[str]:
    """Group positioned OCR/PDF tokens into pipe-delimited horizontal rows."""
    if not tokens:
        return []

    ordered = sorted(tokens, key=lambda t: (t[2], t[0]))
    rows: list[list[tuple[float, float, float, str]]] = []
    row_ys: list[float] = []

    for tok in ordered:
        if rows and abs(tok[2] - row_ys[-1]) <= y_tol:
            rows[-1].append(tok)
            row_ys[-1] = sum(t[2] for t in rows[-1]) / len(rows[-1])
        else:
            rows.append([tok])
            row_ys.append(tok[2])

    lines: list[str] = []
    for row in rows:
        row.sort(key=lambda t: t[0])
        cells: list[list[str]] = [[row[0][3]]]
        prev_x1 = row[0][1]
        for x0, x1, _yc, txt in row[1:]:
            if x0 - prev_x1 > gap_threshold:
                cells.append([txt])
            else:
                cells[-1].append(txt)
            prev_x1 = max(prev_x1, x1)
        rendered = " | ".join(" ".join(c).strip() for c in cells if any(c))
        if rendered:
            lines.append(rendered)
    return lines


def _extract_digital_pdf(file_bytes: bytes) -> tuple[str, int]:
    """Extract row-aligned text from a digital PDF using pdfplumber word coordinates."""
    lines: list[str] = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        page_count = len(pdf.pages)
        for page in pdf.pages:
            words = page.extract_words(keep_blank_chars=False, use_text_flow=False) or []
            if words:
                tokens = [
                    (
                        float(w["x0"]),
                        float(w["x1"]),
                        (float(w["top"]) + float(w["bottom"])) / 2.0,
                        str(w["text"]).strip(),
                    )
                    for w in words
                    if str(w.get("text", "")).strip()
                ]
                lines.extend(_group_tokens_into_rows(tokens, y_tol=4.5, gap_threshold=14.0))
                continue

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


def _scan_dark_border(gray, columns: range, y0: int, y1: int, step: int) -> int:
    """Return the boundary x-coordinate of a solid dark border strip, or -1 if none."""
    from PIL import ImageStat

    w = gray.size[0]
    boundary = -1
    for x in columns:
        box = (max(0, x), y0, min(w, x + step), y1)
        if ImageStat.Stat(gray.crop(box)).mean[0] < 125:
            boundary = x + step if columns.step > 0 else x
        elif boundary >= 0 and abs(x - boundary) >= step:
            break
    return boundary


def _whiten_dark_sidebars(gray):
    """Blank out decorative dark vertical sidebars on outer edges that corrupt --psm 6 lines."""
    from PIL import ImageDraw

    w, h = gray.size
    if w < 200 or h < 200:
        return gray
    y0, y1 = int(h * 0.15), int(h * 0.85)
    step = 4
    margin_w = int(w * 0.12)
    draw = None

    left_end = _scan_dark_border(gray, range(0, margin_w, step), y0, y1, step)
    if left_end > 0:
        draw = ImageDraw.Draw(gray)
        draw.rectangle((0, 0, min(w, left_end + 4), h), fill=255)

    right_start = _scan_dark_border(gray, range(w - step, w - margin_w, -step), y0, y1, step)
    if right_start >= 0:
        draw = draw or ImageDraw.Draw(gray)
        draw.rectangle((max(0, right_start - 4), 0, w, h), fill=255)
    return gray


def _preprocess_for_ocr(img):
    """Correct EXIF orientation, keep colored text crisp, strip dark sidebars, and upscale small screenshots."""
    from PIL import Image, ImageChops, ImageOps

    oriented = ImageOps.exif_transpose(img)
    if oriented.mode in ("RGB", "RGBA"):
        rgb = oriented.convert("RGB")
        r, g, b = rgb.split()
        # Minimum channel keeps orange/red/blue text as dark as black text against white
        gray = ImageChops.darker(ImageChops.darker(r, g), b)
    else:
        gray = oriented.convert("L")
    gray = _whiten_dark_sidebars(gray)
    scale = max(1, min(4, round(2200 / max(1, gray.width))))
    if scale > 1:
        gray = gray.resize(
            (gray.width * scale, gray.height * scale),
            Image.Resampling.LANCZOS,
        )
    if max(gray.width, gray.height) > 3100:
        gray.thumbnail((3100, 3100), Image.Resampling.LANCZOS)
    contrasted = ImageOps.autocontrast(gray, cutoff=0)
    # Darken mid-tone colored text (e.g. orange values ~135-170) while keeping paper >=232 crisp white
    def _tone_curve(p: int) -> int:
        if p > 232:
            return 255
        if p >= 215:
            return p
        return max(0, int(((p / 215.0) ** 3.0) * 215))

    return contrasted.point(_tone_curve)


def _encode_image_for_vision(img_bytes: bytes) -> tuple[str, str]:
    """Normalize orientation, resize oversized images, and encode quickly under Groq Vision limits."""
    from PIL import Image, ImageOps

    img = ImageOps.exif_transpose(Image.open(io.BytesIO(img_bytes))).convert("RGB")
    max_dim = 1800
    if max(img.width, img.height) > max_dim:
        img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

    buf = io.BytesIO()
    if max(img.width, img.height) <= 1400:
        img.save(buf, format="PNG", compress_level=3)
        mime = "image/png"
    else:
        img.save(buf, format="JPEG", quality=92)
        mime = "image/jpeg"
    if buf.tell() > 2_500_000:
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=85)
        mime = "image/jpeg"
    return mime, base64.b64encode(buf.getvalue()).decode("ascii")


def _extract_with_groq_vision(image_bytes_list: list[bytes], settings: Settings) -> str:
    """Use Groq Vision strictly for verbatim single-line transcription (never column-splitting)."""
    from groq import Groq

    client = Groq(
        api_key=settings.groq_api_key,
        timeout=max(settings.groq_timeout_seconds, 28.0),
    )
    prompt = (
        "Transcribe ONLY the laboratory test rows from this image strictly one printed horizontal line at a time.\n"
        "Output plain text ONLY (no JSON, no markdown, no bullets, no commentary).\n"
        "CRITICAL RULES:\n"
        "- Each line MUST be ONE complete horizontal row left-to-right "
        "(e.g. SODIUM 134L MMOL/L 136-146 or B/C RATIO 21H 6-20 or RISK RATIO 3.21).\n"
        "- Keep glued flags like 134L, 4.9H, 3.0L attached to the number, and keep negative signs like -23.5.\n"
        "- Include EVERY numeric test row on the page (even over faint watermarks, 'Blood Morphology' if it has a number and range, and both percentage and Absolute Count rows or rows with similar names in different units).\n"
        "- When consecutive rows have similar ranges (like Blood Morphology, PDW, PCT), keep each row's exact value and range aligned on its own line—never shift numbers between rows.\n"
        "- NEVER borrow a unit or reference range from another row when a column is blank on that line.\n"
        "- Ignore footnote markers like '=1=' and ignore any 'COMMENTS' / 'FEMALE RATIO / MALE RATIO' tables at the bottom.\n"
        "- Omit patient name, patient ID, DOB, age, sex, doctor name, and hospital header."
    )

    pages: list[str] = []
    for img_bytes in image_bytes_list:
        mime, b64 = _encode_image_for_vision(img_bytes)

        resp = client.chat.completions.create(
            model=settings.groq_vision_model,
            temperature=0.0,
            max_tokens=2400,
            extra_body={"reasoning_effort": "none"},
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
        content = re.sub(r"^```[a-zA-Z]*\n?|```$", "", content).strip()
        if not content:
            continue
        if content.startswith("{"):
            try:
                data = json.loads(content)
                lines_list = data.get("lines") if isinstance(data, dict) else None
                if isinstance(lines_list, list):
                    cleaned_lines = [str(line).strip() for line in lines_list if str(line).strip()]
                    if cleaned_lines:
                        pages.append("\n".join(cleaned_lines))
                        continue
            except Exception:
                pass
        pages.append(content)
    return "\n".join(pages).strip()


def _extract_with_tesseract(image_bytes_list: list[bytes]) -> str:
    """Use local Tesseract OCR in line-preserving --psm 6 mode."""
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
        text = pytesseract.image_to_string(processed, config="--oem 1 --psm 6")
        if text.strip():
            texts.append(text.strip())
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


def _run_groq_vision_pipeline(
    images: list[bytes],
    page_count: int,
    settings: Settings,
) -> OCRResult:
    """Run dual Tesseract + Groq Vision concurrently when available, else Vision with fallback."""
    has_tess = bool(_find_tesseract_cmd())
    if has_tess and len(images) <= 2:
        from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout

        tess_text = ""
        vision_text = ""
        with ThreadPoolExecutor(max_workers=2) as pool:
            f_tess = pool.submit(_extract_with_tesseract, images)
            f_vis = pool.submit(_extract_with_groq_vision, images, settings)
            try:
                vision_text = f_vis.result(timeout=max(settings.groq_timeout_seconds + 12, 35))
            except Exception as exc:
                logger.warning(
                    "Groq Vision OCR failed in dual mode (%s: %s)",
                    type(exc).__name__,
                    str(exc)[:180],
                )
            try:
                tess_text = f_tess.result(timeout=28.0)
            except FuturesTimeout:
                logger.warning("Tesseract OCR timed out in dual mode; continuing with Vision OCR")
            except Exception as exc:
                logger.warning("Tesseract OCR failed in dual mode (%s: %s)", type(exc).__name__, str(exc)[:180])

        if tess_text and vision_text:
            return OCRResult(
                text=tess_text,
                secondary_text=vision_text,
                engine_used="dual_tesseract_vision",
                page_count=page_count,
            )
        if tess_text:
            return OCRResult(text=tess_text, engine_used="tesseract_local", page_count=page_count)
        if vision_text:
            return OCRResult(text=vision_text, engine_used="groq_vision_ocr", page_count=page_count)
        raise OCRUnavailableError("Both Tesseract and Groq Vision failed to extract readable text.")

    try:
        text = _extract_with_groq_vision(images, settings)
        if text:
            return OCRResult(text=text, engine_used="groq_vision_ocr", page_count=page_count)
        logger.warning("Groq Vision OCR returned empty text; falling back if Tesseract is available")
    except Exception as exc:
        logger.warning("Groq Vision OCR failed (%s); falling back if Tesseract is available", type(exc).__name__)
        if not has_tess:
            raise
    if has_tess:
        return OCRResult(text=_extract_with_tesseract(images), engine_used="tesseract_local", page_count=page_count)
    raise OCRUnavailableError("Groq Vision OCR returned no text and Tesseract is not installed.")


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
        return OCRResult(text=_extract_with_textract(images, settings), engine_used="aws_textract", page_count=page_count)
    if provider == "documentai":
        return OCRResult(text=_extract_with_document_ai(images, settings), engine_used="google_document_ai", page_count=page_count)
    if provider == "groq_vision":
        return _run_groq_vision_pipeline(images, page_count, settings)
    if provider == "tesseract":
        return OCRResult(text=_extract_with_tesseract(images), engine_used="tesseract_local", page_count=page_count)

    raise OCRUnavailableError(f"Unsupported OCR provider: {provider}")
