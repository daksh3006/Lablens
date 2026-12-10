import re

from app.models.schemas import CuratedTestInfo, ParsedBiomarker
from app.services.flagging import (
    check_biomarker_sanity,
    compute_deterministic_flag,
    parse_reference_range,
)
from app.services.knowledge_base import normalize_test_key

_PII_LINE_RE = re.compile(
    r"^\s*(?:patient\s*(?:name|id)|name\b|mrn|uhid|dob|date\b|age\b|sex\b|doctor\b|"
    r"attending\s*dr|account\s*number|mec\.?\s*rec|ns:\s*med|rm/bed|"
    r"phone|mobile|email|address|referred\s*by|rererred\s*by|sample\s*coll|collection\s*on|"
    r"reporting\s*date|barcode|lab\s*no|test\s*id|digitally\s*signed|gnu\s*public\s*key|"
    r"smith,|workplacelabreport|visit:|autov[ií]a|las\s+palmas|spain\b|vadodara|gujarat|india\b|"
    r"shrenik\s+park|home\s+collection|[nl]ot\s+for\s+medico|.*\bmedico\s*legal\s*purpose|page\s+\d+\s+of\s+\d+|billing\s+software|path\s+lab|dr\.\s)\b",
    re.IGNORECASE,
)
_HEADER_NOISE_RE = re.compile(
    r"^(?:test\s*name|test\b|investigation|parameter|analyte|result|value|observed\s*values?|unit|units|"
    r"reference|bio\.?\s*ref|normal\s*(?:range|values)|complete\s+blood\s+count|complete\s+haemogram|"
    r"laboratory\s+report|pathology\s+lab\s+report|final\s+report|chemistry\b|hematology\b|coronary\s+risk\s+profile|"
    r"erythrocytes\s+count|leucocytes\s+count|platelets\s+count|rbc\s+morphology|wbc\s+morphology|platelets\s+morphology|"
    r"comments?\b|female\s+ratio|male\s+ratio|page\s*:?\s*\d+|=\d+=)\b",
    re.IGNORECASE,
)
_PIPE_NUM_FLAG_RE = re.compile(r"^(-?\d+(?:,\d{3})*(?:\.\d+)?)\s*([HL]{1,2})?$")

_RANGE_PATTERN = (
    r"(?:\d+(?:\.\d+)?\s*(?:-|–|—|~|to)\s*\d+(?:\.\d+)?|"
    r"(?:<=|<|>=|>|up\s*to)\s*\d+(?:\.\d+)?)"
)

_UNIT_TOKEN = r"(?:10\^\d+\s*)?[a-zA-Z%µμ/\^\d.]+(?:\s*/[a-zA-Zµμ.\d]+)?"

# Unified single-line row pattern: <Name> <Value>[H|L] [<Unit>] <Range> [=1=]
_ROW_FLAG_UNIT_RANGE_RE = re.compile(
    rf"^(?P<name>[A-Za-z][A-Za-z0-9\s/(),.\-%#]{{1,55}}?)\s+"
    rf"(?P<value>-?\d+(?:\.\d+)?)(?P<flag>[HL]{{1,2}})?\s+"
    rf"(?:(?P<unit>{_UNIT_TOKEN})\s+)?"
    rf"(?P<range>{_RANGE_PATTERN})\s*(?:=\d=|[.,_|~-]+)?\s*$",
    re.IGNORECASE,
)

# Column order A: <Name> <Value>[H|L] <Range> <Unit>  (e.g., "Hemoglobin 12 11.0 - 16.0 g/dL")
_NAME_VAL_RANGE_UNIT_RE = re.compile(
    rf"^(?P<name>[A-Za-z][A-Za-z0-9\s/(),.\-%#]{{1,55}}?)\s+"
    rf"(?P<value>-?\d+(?:\.\d+)?)(?P<flag>[HL]{{1,2}})?\s+"
    rf"(?P<range>{_RANGE_PATTERN})"
    rf"(?:\s+(?P<unit>{_UNIT_TOKEN}))?(?:\s*[)|.;]+)?$",
    re.IGNORECASE,
)

# Column order B: <Name> <Value>[H|L] <Unit> <Range>  (e.g., "Hemoglobin 12 g/dL 11.0 - 16.0")
_NAME_VAL_UNIT_RANGE_RE = re.compile(
    rf"^(?P<name>[A-Za-z][A-Za-z0-9\s/(),.\-%#]{{1,55}}?)\s+"
    rf"(?P<value>-?\d+(?:\.\d+)?)(?P<flag>[HL]{{1,2}})?\s*"
    rf"(?P<unit>{_UNIT_TOKEN})?\s+"
    rf"(?P<range>{_RANGE_PATTERN}.*)$",
    re.IGNORECASE,
)

# Colon format: <Name>: <Value>[H|L] <Unit> (<Range>)
_COLON_LINE_RE = re.compile(
    rf"^(?P<name>[A-Za-z][A-Za-z0-9\s/(),.\-%#]{{1,55}}?)\s*:\s*"
    rf"(?P<value>-?\d+(?:\.\d+)?)(?P<flag>[HL]{{1,2}})?\s*"
    rf"(?P<unit>{_UNIT_TOKEN})?\s*"
    r"(?:\((?:ref(?:erence)?\s*(?:range)?\s*:?)?\s*(?P<range>[^)]+)\))?$",
    re.IGNORECASE,
)

# Row without a reference range (e.g., "RISK RATIO 3.21 =1=")
_NO_RANGE_ROW_RE = re.compile(
    r"^(?P<name>[A-Za-z][A-Za-z0-9\s/(),.\-%#]{1,55}?)\s+"
    r"(?P<value>-?\d+(?:\.\d+)?)(?P<flag>[HL]{1,2})?"
    r"(?:\s+(?P<unit>[a-zA-Z%µμ/\^][a-zA-Z0-9%µμ/\^*\.\-]*))?"
    r"\s*(?:=\d=)?\s*$"
)

_UNITS_HINT_RE = re.compile(
    r"^(?:g/dl|g/l|mg/dl|mg/l|mmol/l|umol/l|µmol/l|μmol/l|u/l|iu/l|iu/ml|miu/l|uiu/ml|"
    r"k/ul|10\^3/[uµμ]l|10\^6/[uµμ]l|10\^9/l|10\^3cells/[uµμ]l|10\^3\s*cells/[uµμ]l|"
    r"cells/ul|/cumm|/cu\.?mm|%|fl|pg|meq/l|ng/ml|ng/dl|pg/ml|pg/dl|pmol/l|nmol/l|"
    r"mm/hr|mosm/kg|ml/min.*)$",
    re.IGNORECASE,
)
_OCR_EXP_UNIT_RE = re.compile(
    r"(?:\b10\s*[%^°*'\"]?\s*([36])\s*[f/]?\s*[uµμ]L|\b10\s*([36])\s*(?:f|/)\s*[uµμ]L)\b",
    re.IGNORECASE,
)
_OCR_EXP9_UNIT_RE = re.compile(
    r"\b10\s*[%^°*'\"]?\s*9\s*/\s*L\b",
    re.IGNORECASE,
)
_OCR_EXP_CELLS_RE = re.compile(r"\b10\s*(?:[%^°*]|4)\s*3\s*cells\s*/\s*[uµμ]L\b", re.IGNORECASE)
_OCR_SPACED_EXP_UNIT_RE = re.compile(r"\b(10\^\d+)\s+(/[\wµμ.]+)\b", re.IGNORECASE)
_OCR_TRAILING_DOT_RE = re.compile(r"(\d+(?:\.\d+)?)\.(?=\s+/)")
_OCR_EU_MM_RE = re.compile(r"/eu\.?mm\b", re.IGNORECASE)
_OCR_GDT_RE = re.compile(r"\bg/dt\b", re.IGNORECASE)
_OCR_SPACED_MINUS_RE = re.compile(r"(?<=[A-Za-z)])\s+-\s+(?=\d)")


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
    "10^6/µl": "10^6/µL",
    "10^6/μl": "10^6/µL",
    "10^9/l": "10^9/L",
    "10^3cells/ul": "10^3 cells/uL",
    "10^3 cells/ul": "10^3 cells/uL",
    "cells/ul": "cells/uL",
    "/cumm": "/cumm",
    "/cu.mm": "/cu.mm",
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
    cleaned = re.sub(r"\s*/", "/", unit.strip())
    if not cleaned:
        return None
    return _UNIT_CASE_MAP.get(cleaned.lower(), cleaned)


_OCR_LEADING_NOISE_RE = re.compile(
    r"^(?:[a-zA-Z]{1,2}[.)]|QO\.?|ae|T|(?:me|al|oO|oo|x|ben|Be)(?=\s+[A-Z]))\s+"
)


def _clean_ocr_line(line: str) -> str:
    """Fix common deterministic OCR punctuation artifacts in lab lines."""
    s = _OCR_EXP_UNIT_RE.sub(
        lambda m: f"10^{m.group(1) or m.group(2)}/uL",
        line.strip(),
    )
    s = _OCR_EXP9_UNIT_RE.sub("10^9/L", s)
    s = _OCR_EXP_CELLS_RE.sub("10^3cells/uL", s)
    s = _OCR_SPACED_EXP_UNIT_RE.sub(r"\1\2", s)
    s = _OCR_TRAILING_DOT_RE.sub(r"\1", s)
    s = _OCR_EU_MM_RE.sub("/cu.mm", s)
    s = _OCR_GDT_RE.sub("g/dL", s)
    s = _OCR_SPACED_MINUS_RE.sub(" -", s)
    s = _OCR_LEADING_NOISE_RE.sub("", s)
    return s.strip()


def redact_pii_lines(raw_text: str) -> str:
    """Remove obvious patient-identifying header lines before sending context to an LLM."""
    kept: list[str] = []
    for line in raw_text.splitlines():
        if _PII_LINE_RE.match(line):
            continue
        kept.append(line)
    return "\n".join(kept)


def _match_curated_test(
    raw_name: str,
    alias_index: dict[str, CuratedTestInfo],
    unit: str | None = None,
) -> CuratedTestInfo | None:
    norm = normalize_test_key(raw_name)
    norm_unit = (unit or "").strip().lower()
    # Guru Pathology Lab prints MCHC as "Mean Corpuscular Hemoglobin" with unit g/dL (range ~29-34.5)
    if norm == "mean corpuscular hemoglobin" and norm_unit in {"g/dl", "g/l"}:
        mchc = alias_index.get("mchc")
        if mchc:
            return mchc

    is_abs_name = any(tok in norm.split() for tok in ("absolute", "abs")) or " abs" in norm
    is_pct_name = (" pct" in norm) or ("percentage" in norm.split()) or ("percent" in norm.split())

    def _compatible(info: CuratedTestInfo) -> bool:
        if is_abs_name and info.test_id.endswith("_pct"):
            return False
        if is_pct_name and info.test_id.endswith("_abs"):
            return False
        return True

    if norm in alias_index and _compatible(alias_index[norm]):
        return alias_index[norm]
    # Word-boundary fallback only (never raw substring, so 'vldl chol' cannot match 'ldl c')
    for alias, info in sorted(alias_index.items(), key=lambda kv: len(kv[0]), reverse=True):
        if len(alias) >= 4 and _compatible(info) and re.search(rf"(?:^|\s){re.escape(alias)}(?:\s|$)", norm):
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
    printed_flag: str | None = None,
) -> ParsedBiomarker:
    ref = parse_reference_range(raw_range)
    norm_unit = _normalize_unit_casing(unit)
    curated = _match_curated_test(name, alias_index, unit=norm_unit)
    computed_flag, pos = compute_deterministic_flag(value, ref)
    needs_verify, verify_reason = check_biomarker_sanity(
        curated.test_id if curated else None,
        value,
        norm_unit,
        ref,
        computed_flag=computed_flag,
        printed_flag=printed_flag,
    )
    if needs_verify:
        flag = "verify"
        pos = None
    else:
        flag = computed_flag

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
        printed_flag=printed_flag,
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
    printed_flag: str | None = None
    unit: str | None = None
    raw_range: str | None = None

    for cell in cells[1:]:
        if re.fullmatch(r"=\d=", cell):
            continue
        if value is None:
            m = _PIPE_NUM_FLAG_RE.fullmatch(cell.replace(",", ""))
            if m:
                value = float(m.group(1))
                value_text = m.group(1)
                printed_flag = m.group(2)
                continue
            parts = cell.split()
            if parts:
                pm = _PIPE_NUM_FLAG_RE.fullmatch(parts[0].replace(",", ""))
                if pm:
                    value = float(pm.group(1))
                    value_text = pm.group(1)
                    printed_flag = pm.group(2)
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
        name,
        value_text,
        value,
        unit,
        raw_range,
        alias_index,
        raw_line=line,
        printed_flag=printed_flag,
    )


_CANDIDATE_ROW_RE = re.compile(
    r"^[A-Za-z][^|\n]{1,55}?(?:\s*\|\s*|\s+)-?\d+(?:\.\d+)?[HL]{0,2}(?:\s|$|\|)"
)


def count_candidate_lab_rows(cleaned_text: str) -> int:
    """Count lines that look like a lab measurement row (to detect missed rows)."""
    count = 0
    in_comments = False
    for raw_line in cleaned_text.splitlines():
        line = _clean_ocr_line(raw_line)
        if not line:
            continue
        if re.match(r"^\s*comments?\s*:?\s*$", line, re.IGNORECASE):
            in_comments = True
            continue
        if in_comments:
            if re.match(r"^(?:chemistry|coronary\s+risk\s+profile|complete\s+blood\s+count)\b", line, re.IGNORECASE):
                in_comments = False
            continue
        if _HEADER_NOISE_RE.match(line) or _PII_LINE_RE.match(line):
            continue
        if re.search(r"\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b|\b\d{1,2}:\d{2}\b", line):
            continue
        if _CANDIDATE_ROW_RE.match(line) and (
            "|" in line or re.search(_RANGE_PATTERN, line, re.IGNORECASE)
        ):
            count += 1
    return count


_SECTION_HEADER_RE = re.compile(
    r"^(?:-+\s*)?(chemistry|coronary\s+risk\s+profile|lipid\s+panel|complete\s+blood\s+count|hematology|liver\s+function|kidney\s+function)\b",
    re.IGNORECASE,
)
_UNITLESS_TEST_IDS = {"bun_creatinine_ratio", "risk_ratio"}


def _mark_verify(item: ParsedBiomarker, reason: str) -> None:
    """Mark a parsed biomarker as needing manual verification and hide misleading range bars."""
    item.flag = "verify"
    item.needs_verification = True
    item.range_position = None
    item.verification_reason = reason


def _section_bucket(item: ParsedBiomarker, explicit_section: str) -> str:
    if explicit_section != "general":
        return explicit_section
    return "lipid" if item.panel == "Lipid Panel" else "non_lipid"


def _apply_post_parse_checks(
    results: list[ParsedBiomarker],
    section_map: dict[int, str] | None = None,
) -> list[ParsedBiomarker]:
    """Apply report-level H/L consistency and section-shift rules after parsing all rows."""
    uses_flags = any(b.printed_flag for b in results)
    if uses_flags:
        for b in results:
            if b.flag in ("above", "below") and not b.printed_flag and not b.needs_verification:
                _mark_verify(
                    b,
                    "The report prints its own H/L flags, but none was printed "
                    "for this row. Please check the range against your paper report.",
                )

    # Section-shift rule: if >= 2 rows in a section are marked Verify, any row with
    # missing range or missing unit in that same section (e.g. Magnesium at end of shift) -> Verify.
    shifted_counts: dict[str, int] = {}
    for b in results:
        sec = _section_bucket(b, (section_map or {}).get(id(b), "general"))
        if b.needs_verification:
            shifted_counts[sec] = shifted_counts.get(sec, 0) + 1

    for b in results:
        if b.needs_verification:
            continue
        sec = _section_bucket(b, (section_map or {}).get(id(b), "general"))
        if shifted_counts.get(sec, 0) >= 2:
            missing_range = b.flag == "unknown"
            missing_unit = not b.unit and (b.matched_test_id not in _UNITLESS_TEST_IDS)
            if missing_range or missing_unit:
                _mark_verify(
                    b,
                    "Neighboring rows in this section had shifted units or ranges, "
                    "so this missing range or unit should be verified against your paper report.",
                )

    return results


def _row_match_key(item: ParsedBiomarker) -> str:
    return item.matched_test_id or normalize_test_key(item.raw_name)


def merge_dual_ocr_results(
    primary_rows: list[ParsedBiomarker],
    secondary_rows: list[ParsedBiomarker],
) -> list[ParsedBiomarker]:
    """Compare primary (Tesseract) and secondary (Vision) rows; mark disagreements Verify."""
    sec_by_key = {_row_match_key(r): r for r in secondary_rows}
    seen_keys: set[str] = set()
    merged: list[ParsedBiomarker] = []

    for t in primary_rows:
        key = _row_match_key(t)
        seen_keys.add(key)
        v = sec_by_key.get(key)
        if v is None:
            _mark_verify(t, "Two OCR readers did not agree on this row (missing in second reader).")
            merged.append(t)
            continue

        same_val = t.value == v.value
        same_ref = (
            t.reference_range.low == v.reference_range.low
            and t.reference_range.high == v.reference_range.high
        )
        if not same_val or not same_ref:
            _mark_verify(t, "Two OCR readers did not agree on this row's value or reference range.")
            merged.append(t)
            continue

        t_unit = (t.unit or "").strip()
        v_unit = (v.unit or "").strip()
        if t.matched_test_id in _UNITLESS_TEST_IDS and (not t_unit or not v_unit):
            # Ratio tests do not have units; ignore spurious unit text from a single reader
            t.unit = None
        elif t_unit.lower() != v_unit.lower():
            t_valid = bool(t_unit and _UNITS_HINT_RE.match(t_unit))
            v_valid = bool(v_unit and _UNITS_HINT_RE.match(v_unit))
            if v_valid and not t_valid:
                t.unit = v.unit
                recomputed_flag, recomputed_pos = compute_deterministic_flag(t.value, t.reference_range)
                needs_v, reason = check_biomarker_sanity(
                    t.matched_test_id,
                    t.value if t.value is not None else 0.0,
                    t.unit,
                    t.reference_range,
                    computed_flag=recomputed_flag,
                    printed_flag=t.printed_flag,
                )
                if needs_v and reason:
                    _mark_verify(t, reason)
                else:
                    t.flag = recomputed_flag
                    t.range_position = recomputed_pos
                    t.needs_verification = False
                    t.verification_reason = None
            elif t_valid and not v_valid:
                pass
            else:
                _mark_verify(t, "Two OCR readers did not agree on this row's unit.")

        merged.append(t)

    for v in secondary_rows:
        key = _row_match_key(v)
        if key not in seen_keys:
            _mark_verify(v, "Only one OCR reader detected this row—please verify against your paper report.")
            merged.append(v)

    return _apply_post_parse_checks(merged)


def parse_lab_report(
    raw_text: str,
    alias_index: dict[str, CuratedTestInfo],
) -> list[ParsedBiomarker]:
    """Parse structured lab rows from extracted report text without using an LLM."""
    results: list[ParsedBiomarker] = []
    seen_names: set[str] = set()
    section_map: dict[int, str] = {}
    current_section = "general"
    in_comments = False

    for raw_line in raw_text.splitlines():
        line = _clean_ocr_line(raw_line)
        if not line:
            continue
        if re.match(r"^\s*comments?\s*:?\s*$", line, re.IGNORECASE):
            in_comments = True
            continue
        if sec_m := _SECTION_HEADER_RE.match(line):
            current_section = sec_m.group(1).lower()
            in_comments = False
            continue
        if in_comments:
            continue
        if _HEADER_NOISE_RE.match(line) or _PII_LINE_RE.match(line):
            continue

        item: ParsedBiomarker | None = None
        if "|" in line:
            item = _parse_pipe_row(line, alias_index)
        else:
            m = (
                _NAME_VAL_RANGE_UNIT_RE.match(line)
                or _ROW_FLAG_UNIT_RANGE_RE.match(line)
                or _NAME_VAL_UNIT_RANGE_RE.match(line)
                or _COLON_LINE_RE.match(line)
                or _NO_RANGE_ROW_RE.match(line)
            )
            if m:
                name = m.group("name").strip(" -:")
                val_str = m.group("value").strip()
                group_dict = m.groupdict()
                printed_flag = group_dict.get("flag")
                if printed_flag and printed_flag not in ("H", "L", "HH", "LL"):
                    # Lowercase letter after value is not a printed H/L flag (e.g. unit)
                    printed_flag = None
                unit = (group_dict.get("unit") or "").strip() or None
                raw_range = (group_dict.get("range") or "").strip() or None
                try:
                    value = float(val_str)
                except ValueError:
                    continue
                item = _build_biomarker(
                    name,
                    val_str,
                    value,
                    unit,
                    raw_range,
                    alias_index,
                    raw_line=line,
                    printed_flag=printed_flag,
                )

        if item:
            dedup_key = (
                item.matched_test_id
                or f"{normalize_test_key(item.display_name)}|{normalize_test_key(item.unit or '')}"
            )
            if dedup_key not in seen_names:
                seen_names.add(dedup_key)
                section_map[id(item)] = current_section
                results.append(item)

    return _apply_post_parse_checks(results, section_map=section_map)
