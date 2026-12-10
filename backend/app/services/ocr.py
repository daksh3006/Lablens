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
    """Use Groq Vision strictly for row-by-row JSON lab transcription (never range flagging)."""
    import json
    from groq import Groq

    client = Groq(
        api_key=settings.groq_api_key,
        timeout=settings.groq_timeout_seconds,
    )
    prompt = (
        "Extract ONLY the laboratory test rows from this image strictly row by row.\n"
        "Return strict JSON: "
        '{"rows": [{"test_name": string, "result": string, "unit": string, "reference_range": string}]}.\n'
        "CRITICAL ALIGNMENT RULES:\n"
        "- Read strictly across ONE printed horizontal line at a time.\n"
        "- Include any H or L flag glued to or next to the result (e.g. '134L', '4.9H', '3.0L') inside \"result\".\n"
        "- NEVER shift or borrow a unit or reference range from a row above or below. If a cell is blank on that row (e.g. B/C RATIO or RISK RATIO), use \"\".\n"
        "- Ignore footnote markers like '=1=' and ignore any 'COMMENTS' / 'FEMALE RATIO / MALE RATIO' reference tables at the bottom.\n"
        "- Copy test names (e.g. VLDL CHOL, LDL CHOL), numbers, decimal points, and ranges verbatim.\n"
        "- Omit patient name, patient ID, DOB, age, sex, doctor name, and hospital header."
    )

    pages: list[str] = []
    for img_bytes in image_bytes_list:
        mime, b64 = _encode_image_for_vision(img_bytes)

        resp = client.chat.completions.create(
            model=settings.groq_vision_model,
            temperature=0.0,
            max_tokens=2400,
            response_format={"type": "json_object"},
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
        if not content:
            continue
        try:
            data = json.loads(content)
            rows = data.get("rows") if isinstance(data, dict) else None
            if isinstance(rows, list):
                row_lines = []
                for row in rows:
                    if not isinstance(row, dict):
                        continue
                    parts = [
                        str(row.get("test_name") or "").strip(),
                        str(row.get("result") or "").strip(),
                        str(row.get("unit") or "").strip(),
                        str(row.get("reference_range") or "").strip(),
                    ]
                    cleaned = [p for p in parts if p]
                    if len(cleaned) >= 2:
                        row_lines.append(" | ".join(cleaned))
                if row_lines:
                    pages.append("\n".join(row_lines))
                    continue
        except Exception:
            pass
        pages.append(content)
    return "\n".join(pages).strip()


def _extract_with_tesseract(image_bytes_list: list[bytes]) -> str:
    """Use local Tesseract OCR with coordinate-grouped row alignment."""
    tesseract_cmd = _find_tesseract_cmd()
    if not tesseract_cmd:
        raise OCRUnavailableError(
            "Tesseract binary was not found on PATH. Install Tesseract OCR or configure AWS Textract / Google Document AI."
        )
    import pytesseract
    from PIL import Image
    from pytesseract import Output

    pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
    os.environ.setdefault("OMP_THREAD_LIMIT", "1")
    texts: list[str] = []
    for img_bytes in image_bytes_list:
        img = Image.open(io.BytesIO(img_bytes))
        processed = _preprocess_for_ocr(img)
        data = pytesseract.image_to_data(
            processed, config="--oem 1 --psm 6", output_type=Output.DICT
        )
        tokens: list[tuple[float, float, float, str]] = []
        heights: list[float] = []
        n = len(data.get("text", []))
        for i in range(n):
            txt = str(data["text"][i] or "").strip()
            if not txt:
                continue
            x0 = float(data["left"][i])
            w = float(data["width"][i])
            top = float(data["top"][i])
            h = float(data["height"][i])
            if w <= 0 or h <= 0:
                continue
            tokens.append((x0, x0 + w, top + h / 2.0, txt))
            heights.append(h)

        if tokens:
            heights.sort()
            median_h = heights[len(heights) // 2]
            row_lines = _group_tokens_into_rows(
                tokens,
                y_tol=max(8.0, median_h * 0.6),
                gap_threshold=max(18.0, median_h * 1.35),
            )
            texts.append("\n".join(row_lines))
        else:
            texts.append(pytesseract.image_to_string(processed, config="--oem 1 --psm 6"))
    return "\n".join(t for t in texts if t).strip()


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
