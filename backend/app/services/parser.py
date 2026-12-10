import re

from app.models.schemas import CuratedTestInfo, ParsedBiomarker
from app.services.flagging import (
    check_biomarker_sanity,
    compute_deterministic_flag,
    parse_reference_range,
)
from app.services.knowledge_base import normalize_test_key

_PII_LINE_RE = re.compile(
    r"^\s*(?:patient\s*(?:name|id)|name|mrn|uhid|dob|date\b|age\b|sex\b|doctor\b|"
    r"phone|mobile|email|address|referred\s*by|test\s*id|digitally\s*signed|gnu\s*public\s*key)\b",
    re.IGNORECASE,
)
_HEADER_NOISE_RE = re.compile(
    r"^(?:test\s*name|investigation|parameter|analyte|result|value|unit|units|"
    r"reference|bio\.?\s*ref|normal\s*range|complete\s+blood\s+count|laboratory\s+report|page\s+\d+)\b",
    re.IGNORECASE,
)
_PIPE_NUM_RE = re.compile(r"(-?\d+(?:,\d{3})*(?:\.\d+)?)")

_RANGE_PATTERN = (
    r"(?:\d+(?:\.\d+)?\s*(?:-|–|—|to)\s*\d+(?:\.\d+)?|"
    r"(?:<=|<|>=|>|up\s*to)\s*\d+(?:\.\d+)?)"
)

# Column order A: <Name> <Value> <Range> <Unit>  (e.g., "Hemoglobin 12 11.0 - 16.0 g/dL")
_NAME_VAL_RANGE_UNIT_RE = re.compile(
    rf"^(?P<name>[A-Za-z][A-Za-z0-9\s/(),.\-%#]{{1,55}}?)\s+"
    rf"(?P<value>-?\d+(?:\.\d+)?)\s+"
    rf"(?P<range>{_RANGE_PATTERN})"
    rf"(?:\s+(?P<unit>[a-zA-Z%µμ/\^\d][a-zA-Z0-9%µμ/\^\s.\-]*))?$",
    re.IGNORECASE,
)

# Column order B: <Name> <Value> <Unit> <Range>  (e.g., "Hemoglobin 12 g/dL 11.0 - 16.0")
_NAME_VAL_UNIT_RANGE_RE = re.compile(
    rf"^(?P<name>[A-Za-z][A-Za-z0-9\s/(),.\-%#]{{1,55}}?)\s+"
    rf"(?P<value>-?\d+(?:\.\d+)?)\s*"
    rf"(?P<unit>[a-zA-Z%µμ/\^\d]+(?:/[a-zA-Z\d]+)?)?\s+"
    rf"(?P<range>{_RANGE_PATTERN}.*)$",
    re.IGNORECASE,
)

# Colon format: <Name>: <Value> <Unit> (<Range>)
_COLON_LINE_RE = re.compile(
    r"^(?P<name>[A-Za-z][A-Za-z0-9\s/(),.\-%#]{1,55}?)\s*:\s*"
    r"(?P<value>-?\d+(?:\.\d+)?)\s*"
    r"(?P<unit>[a-zA-Z%µμ/\^\d]+(?:/[a-zA-Z\d]+)?)?\s*"
    r"(?:\((?:ref(?:erence)?\s*(?:range)?\s*:?)?\s*(?P<range>[^)]+)\))?$",
    re.IGNORECASE,
)

_UNITS_HINT_RE = re.compile(
    r"^(?:g/dl|g/l|mg/dl|mg/l|mmol/l|umol/l|µmol/l|μmol/l|u/l|iu/l|iu/ml|miu/l|uiu/ml|k/ul|10\^3/ul|10\^6/ul|cells/ul|/cumm|%|fl|pg|meq/l|ng/ml|ng/dl|pg/ml|pg/dl|pmol/l|nmol/l|mm/hr|mosm/kg|ml/min.*)$",
    re.IGNORECASE,
)
_OCR_EXP_UNIT_RE = re.compile(r"\b10%\s*([36])/uL\b", re.IGNORECASE)


_UNIT_CASE_MAP: dict[str, str] = {
    "g/dl": "g/dL",
    "mg/dl": "mg/dL",
    "mmol/l": "mmol/L",
    "umol/l": "umol/L",
    "µmol/l": "µmol/L",
    "u/l": "U/L",
    "iu/l": "IU/L",
    "miu/l": "mIU/L",
    "uiu/ml": "uIU/mL",
    "k/ul": "K/uL",
    "10^3/ul": "10^3/uL",
    "10^6/ul": "10^6/uL",
    "cells/ul": "cells/uL",
    "/cumm": "/cumm",
    "%": "%",
    "fl": "fL",
    "pg": "pg",
    "meq/l": "mEq/L",
    "ng/ml": "ng/mL",
    "pg/ml": "pg/mL",
    "mm/hr": "mm/hr",
    "mosm/kg": "mOsm/kg",
    "g/l": "g/L",
}


def _normalize_unit_casing(unit: str | None) -> str | None:
    """Restore canonical clinical unit casing (e.g., MG/DL -> mg/dL, FL -> fL)."""
    if not unit:
        return None
    cleaned = unit.strip()
    if not cleaned:
        return None
    return _UNIT_CASE_MAP.get(cleaned.lower(), cleaned)


def _clean_ocr_line(line: str) -> str:
    """Fix common deterministic OCR punctuation artifacts in lab lines."""
    return _OCR_EXP_UNIT_RE.sub(r"10^\1/uL", line.strip())


def redact_pii_lines(raw_text: str) -> str:
    """Remove obvious patient-identifying header lines before sending context to an LLM."""
    kept: list[str] = []
    for line in raw_text.splitlines():
        if _PII_LINE_RE.match(line):
            continue
        kept.append(line)
    return "\n".join(kept)


def _match_curated_test(
    raw_name: str, alias_index: dict[str, CuratedTestInfo]
) -> CuratedTestInfo | None:
    norm = normalize_test_key(raw_name)
    if norm in alias_index:
        return alias_index[norm]
    # Substring fallback only for longer multi-word names like "Hemoglobin (Hb)"
    if len(norm) >= 5:
        for alias, info in alias_index.items():
            if len(alias) >= 4 and alias in norm:
                return info
    return None


def _build_biomarker(
    name: str,
    val_str: str,
    value: float,
    unit: str | None,
    raw_range: str | None,
    alias_index: dict[str, CuratedTestInfo],
    raw_line: str | None = None,
) -> ParsedBiomarker:
    ref = parse_reference_range(raw_range)
    norm_unit = _normalize_unit_casing(unit)
    curated = _match_curated_test(name, alias_index)
    needs_verify, verify_reason = check_biomarker_sanity(
        curated.test_id if curated else None, value, norm_unit, ref
    )
    if needs_verify:
        flag = "verify"
        pos = None
    else:
        flag, pos = compute_deterministic_flag(value, ref)

    display_source = (raw_line or "").replace(" | ", "  ").strip() or None
    return ParsedBiomarker(
        raw_name=name,
        matched_test_id=curated.test_id if curated else None,
        display_name=curated.display_name if curated else name,
        panel=curated.panel if curated else "Other Lab Results",
        value=value,
        value_text=val_str,
        unit=norm_unit,
        reference_range=ref,
        flag=flag,
        range_position=pos,
        raw_line=display_source,
        needs_verification=needs_verify,
        verification_reason=verify_reason,
        curated_info=curated,
    )


def _parse_pipe_row(
    line: str, alias_index: dict[str, CuratedTestInfo]
) -> ParsedBiomarker | None:
    cells = [c.strip() for c in line.split("|") if c.strip()]
    if len(cells) < 2:
        return None
    name = cells[0]
    if _HEADER_NOISE_RE.match(name) or _PII_LINE_RE.match(name):
        return None

    value: float | None = None
    value_text = ""
    unit: str | None = None
    raw_range: str | None = None

    for cell in cells[1:]:
        if value is None:
            m = _PIPE_NUM_RE.fullmatch(cell.replace(",", ""))
            if m:
                value = float(m.group(1))
                value_text = cell
                continue
            parts = cell.split()
            if parts and _PIPE_NUM_RE.fullmatch(parts[0].replace(",", "")):
                value = float(parts[0].replace(",", ""))
                value_text = parts[0]
                if len(parts) > 1 and _UNITS_HINT_RE.match(parts[1]):
                    unit = parts[1]
                continue
        if unit is None and _UNITS_HINT_RE.match(cell):
            unit = cell
            continue
        parsed_r = parse_reference_range(cell)
        if parsed_r.low is not None or parsed_r.high is not None:
            raw_range = cell

    if value is None:
        return None

    return _build_biomarker(
        name, value_text, value, unit, raw_range, alias_index, raw_line=line
    )


def parse_lab_report(
    raw_text: str,
    alias_index: dict[str, CuratedTestInfo],
) -> list[ParsedBiomarker]:
    """Parse structured lab rows from extracted report text without using an LLM."""
    results: list[ParsedBiomarker] = []
    seen_names: set[str] = set()

    for raw_line in raw_text.splitlines():
        line = _clean_ocr_line(raw_line)
        if not line or _HEADER_NOISE_RE.match(line) or _PII_LINE_RE.match(line):
            continue

        item: ParsedBiomarker | None = None
        if "|" in line:
            item = _parse_pipe_row(line, alias_index)
        else:
            m = (
                _NAME_VAL_RANGE_UNIT_RE.match(line)
                or _NAME_VAL_UNIT_RANGE_RE.match(line)
                or _COLON_LINE_RE.match(line)
            )
            if m:
                name = m.group("name").strip(" -:")
                val_str = m.group("value").strip()
                unit = (m.group("unit") or "").strip() or None
                raw_range = (m.group("range") or "").strip() or None
                try:
                    value = float(val_str)
                except ValueError:
                    continue
                item = _build_biomarker(
                    name, val_str, value, unit, raw_range, alias_index, raw_line=line
                )

        if item:
            dedup_key = normalize_test_key(item.display_name)
            if dedup_key not in seen_names:
                seen_names.add(dedup_key)
                results.append(item)

    return results
