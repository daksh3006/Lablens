import re
from app.models.schemas import FlagStatus, ReferenceRange

_RANGE_BETWEEN_RE = re.compile(
    r"(-?\d+(?:\.\d+)?)\s*(?:-|–|—|~|to)\s*(-?\d+(?:\.\d+)?)",
    re.IGNORECASE,
)
_RANGE_UPPER_RE = re.compile(r"(?:<=|<|up\s*to)\s*(-?\d+(?:\.\d+)?)", re.IGNORECASE)
_RANGE_LOWER_RE = re.compile(r"(?:>=|>)\s*(-?\d+(?:\.\d+)?)", re.IGNORECASE)


def parse_reference_range(raw: str | None) -> ReferenceRange:
    """Parse a lab report's reference range string into numeric bounds."""
    if not raw or not raw.strip():
        return ReferenceRange(raw=raw)

    cleaned = raw.strip().replace(",", "")
    if m := _RANGE_BETWEEN_RE.search(cleaned):
        low = float(m.group(1))
        high = float(m.group(2))
        if low <= high:
            return ReferenceRange(low=low, high=high, raw=raw.strip())
    if m := _RANGE_UPPER_RE.search(cleaned):
        return ReferenceRange(low=None, high=float(m.group(1)), raw=raw.strip())
    if m := _RANGE_LOWER_RE.search(cleaned):
        return ReferenceRange(low=float(m.group(1)), high=None, raw=raw.strip())
    return ReferenceRange(raw=raw.strip())


def compute_deterministic_flag(
    value: float | None,
    ref: ReferenceRange,
) -> tuple[FlagStatus, float | None]:
    """Deterministically compare a numeric value against the report's reference range.

    Never delegates range status classification to an LLM.
    Returns (flag, normalized_bar_position in [0.0, 1.0] if both bounds exist).
    """
    if value is None:
        return "unknown", None

    if ref.low is not None and ref.high is not None:
        span = ref.high - ref.low
        pos = 0.5 if span <= 0 else (value - ref.low) / span
        # Map into [0.0, 1.0] where [0.25, 0.75] represents the normal band
        visual_pos = max(0.04, min(0.96, 0.25 + pos * 0.5))
        if value < ref.low:
            return "below", visual_pos
        if value > ref.high:
            return "above", visual_pos
        return "within", visual_pos

    if ref.high is not None:
        if ref.high <= 0:
            visual_pos = 0.86 if value > ref.high else 0.35
        elif value <= ref.high:
            # One-sided upper range: green band occupies [0.0, 0.65] from the left edge
            ratio = max(0.0, value / ref.high)
            visual_pos = max(0.04, min(0.63, ratio * 0.65))
        else:
            over = min(1.0, (value - ref.high) / max(ref.high, 1.0))
            visual_pos = min(0.96, 0.70 + over * 0.26)
        if value > ref.high:
            return "above", visual_pos
        return "within", visual_pos

    if ref.low is not None:
        if value < ref.low:
            under = min(1.0, (ref.low - value) / max(abs(ref.low), 1.0))
            visual_pos = max(0.04, 0.30 - under * 0.26)
            return "below", visual_pos
        # One-sided lower range: green band occupies [0.35, 1.0] to the right edge
        over = min(1.0, (value - ref.low) / max(abs(ref.low), 1.0))
        visual_pos = min(0.96, 0.37 + over * 0.55)
        return "within", visual_pos

    return "unknown", None


# Expected units (lowercased) and primary-unit plausible reference bounds to catch misaligned rows.
_SANITY_RULES: dict[str, dict] = {
    "calcium": {
        "units": {"mg/dl", "mmol/l", "meq/l"},
        "primary_unit": "mg/dl",
        "ref_high_min": 5.0,
        "ref_low_max": 12.0,
        "tight": True,
    },
    "magnesium": {
        "units": {"mg/dl", "mmol/l", "meq/l"},
        "primary_unit": "mg/dl",
        "ref_high_min": 1.2,
        "ref_low_max": 4.0,
        "tight": True,
    },
    "total_protein": {
        "units": {"g/dl", "g/l"},
        "primary_unit": "g/dl",
        "ref_high_min": 5.2,
        "ref_low_max": 9.0,
        "tight": True,
    },
    "albumin": {
        "units": {"g/dl", "g/l"},
        "primary_unit": "g/dl",
        "ref_high_min": 3.0,
        "ref_low_max": 5.5,
        "tight": True,
    },
    "bilirubin_total": {
        "units": {"mg/dl", "umol/l", "µmol/l", "μmol/l"},
        "primary_unit": "mg/dl",
        "ref_high_min": 0.4,
        "ref_low_max": 2.0,
        "tight": False,
    },
    "bilirubin_direct": {
        "units": {"mg/dl", "umol/l", "µmol/l", "μmol/l"},
        "primary_unit": "mg/dl",
        "ref_high_min": 0.1,
        "ref_low_max": 1.0,
        "tight": False,
    },
    "alp": {
        "units": {"u/l", "iu/l"},
        "primary_unit": "u/l",
        "ref_high_min": 45.0,
        "ref_low_max": 200.0,
        "tight": False,
    },
    "ast": {
        "units": {"u/l", "iu/l"},
        "primary_unit": "u/l",
        "ref_high_min": 20.0,
        "ref_low_max": 60.0,
        "tight": False,
    },
    "alt": {
        "units": {"u/l", "iu/l"},
        "primary_unit": "u/l",
        "ref_high_min": 15.0,
        "ref_low_max": 60.0,
        "tight": False,
    },
    "ggt": {
        "units": {"u/l", "iu/l"},
        "primary_unit": "u/l",
        "ref_high_min": 20.0,
        "ref_low_max": 80.0,
        "tight": False,
    },
    "sodium": {
        "units": {"meq/l", "mmol/l"},
        "primary_unit": "meq/l",
        "ref_high_min": 135.0,
        "ref_low_max": 150.0,
        "tight": True,
    },
    "potassium": {
        "units": {"meq/l", "mmol/l"},
        "primary_unit": "meq/l",
        "ref_high_min": 4.0,
        "ref_low_max": 6.0,
        "tight": True,
    },
    "chloride": {
        "units": {"meq/l", "mmol/l"},
        "primary_unit": "meq/l",
        "ref_high_min": 95.0,
        "ref_low_max": 115.0,
        "tight": True,
    },
    "bicarbonate": {
        "units": {"meq/l", "mmol/l"},
        "primary_unit": "meq/l",
        "ref_high_min": 20.0,
        "ref_low_max": 35.0,
        "tight": True,
    },
    "hemoglobin": {
        "units": {"g/dl", "g/l", "mmol/l"},
        "primary_unit": "g/dl",
        "ref_high_min": 12.0,
        "ref_low_max": 18.0,
        "tight": True,
    },
    "hematocrit": {
        "units": {"%"},
        "primary_unit": "%",
        "ref_high_min": 35.0,
        "ref_low_max": 55.0,
        "tight": True,
    },
    "hba1c": {
        "units": {"%"},
        "primary_unit": "%",
        "ref_high_min": 5.0,
        "ref_low_max": 8.0,
        "tight": True,
    },
    "total_cholesterol": {
        "units": {"mg/dl", "mmol/l"},
        "primary_unit": "mg/dl",
        "ref_high_min": 120.0,
        "ref_low_max": 260.0,
        "tight": False,
    },
    "ldl": {
        "units": {"mg/dl", "mmol/l"},
        "primary_unit": "mg/dl",
        "ref_high_min": 60.0,
        "ref_low_max": 190.0,
        "tight": False,
    },
    "hdl": {
        "units": {"mg/dl", "mmol/l"},
        "primary_unit": "mg/dl",
        "ref_high_min": 35.0,
        "ref_low_max": 90.0,
        "tight": False,
    },
    "triglycerides": {
        "units": {"mg/dl", "mmol/l"},
        "primary_unit": "mg/dl",
        "ref_high_min": 100.0,
        "ref_low_max": 250.0,
        "tight": False,
    },
    "creatinine": {
        "units": {"mg/dl", "umol/l", "µmol/l", "μmol/l"},
        "primary_unit": "mg/dl",
        "ref_high_min": 0.6,
        "ref_low_max": 2.0,
        "tight": False,
    },
    "glucose": {
        "units": {"mg/dl", "mmol/l"},
        "primary_unit": "mg/dl",
        "ref_high_min": 80.0,
        "ref_low_max": 160.0,
        "tight": False,
    },
    "vldl": {
        "units": {"mg/dl", "mmol/l"},
        "primary_unit": "mg/dl",
        "ref_high_min": 15.0,
        "ref_low_max": 50.0,
        "tight": False,
    },
    "calculated_osmolality": {
        "units": {"mosm/kg", "mosmol/kg"},
        "primary_unit": "mosm/kg",
        "ref_high_min": 270.0,
        "ref_low_max": 310.0,
        "tight": True,
    },
    "bun_creatinine_ratio": {
        "units": {"ratio"},
        "unitless": True,
        "primary_unit": "",
        "ref_high_min": 10.0,
        "ref_low_max": 30.0,
        "tight": False,
    },
    "risk_ratio": {
        "units": {"ratio"},
        "unitless": True,
        "primary_unit": "",
        "ref_high_min": 1.0,
        "ref_low_max": 20.0,
        "tight": False,
    },
}


def check_biomarker_sanity(
    test_id: str | None,
    value: float,
    unit: str | None,
    ref: ReferenceRange,
    computed_flag: FlagStatus | None = None,
    printed_flag: str | None = None,
) -> tuple[bool, str | None]:
    """Detect likely OCR row shifts, unit mismatches, or printed H/L flag disagreements."""
    if printed_flag:
        pf = printed_flag.strip().upper()
        if pf.startswith("H") and computed_flag != "above":
            return True, f"Report printed '{printed_flag}' next to this value, which disagrees with the parsed range status ({computed_flag})."
        if pf.startswith("L") and computed_flag != "below":
            return True, f"Report printed '{printed_flag}' next to this value, which disagrees with the parsed range status ({computed_flag})."

    if not test_id or test_id not in _SANITY_RULES:
        return False, None

    rule = _SANITY_RULES[test_id]
    norm_unit = (unit or "").strip().lower().replace("μ", "µ")

    if norm_unit and rule.get("unitless") and norm_unit not in rule["units"]:
        return True, f"This ratio test does not normally use '{unit}', so that unit may be from an adjacent row."

    if norm_unit and rule["units"] and norm_unit not in rule["units"]:
        return True, f"Unit '{unit}' is unusual for this test and may be from an adjacent row."

    # Check reference range plausibility when in the primary conventional unit (or when unit is missing
    # and the value/range doesn't look like SI mmol/L).
    in_primary_unit = (norm_unit == rule["primary_unit"]) or (not norm_unit)
    if in_primary_unit and (ref.low is not None or ref.high is not None):
        # Guard against missing unit on an SI (mmol/L / g/L / umol/L) report
        si_likely = not norm_unit and (
            ("mmol/l" in rule["units"] and ref.high is not None and ref.high <= 12.0 and value <= 15.0)
            or ("g/l" in rule["units"] and ref.high is not None and ref.high >= 25.0)
            or ("umol/l" in rule["units"] and ref.high is not None and ref.high >= 15.0)
        )
        if not si_likely:
            if ref.high is not None and ref.high < rule["ref_high_min"]:
                return True, f"Reference range ({ref.raw}) looks unusually low for this test and may be shifted."
            if ref.low is not None and ref.low > rule["ref_low_max"]:
                return True, f"Reference range ({ref.raw}) looks unusually high for this test and may be shifted."

    if rule.get("tight") and ref.high is not None and ref.high > 0:
        if value > ref.high * 2.5:
            return True, f"Value ({value}) is more than 2.5x the printed upper bound ({ref.raw}); please verify row alignment."
    if rule.get("tight") and ref.low is not None and ref.low > 0:
        if value < ref.low * 0.35:
            return True, f"Value ({value}) is far below the printed lower bound ({ref.raw}); please verify row alignment."

    return False, None
