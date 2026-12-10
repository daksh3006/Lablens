import re
from app.models.schemas import FlagStatus, ReferenceRange

_RANGE_BETWEEN_RE = re.compile(
    r"(-?\d+(?:\.\d+)?)\s*(?:-|–|—|to)\s*(-?\d+(?:\.\d+)?)",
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
        if value > ref.high:
            return "above", 0.86
        return "within", 0.45

    if ref.low is not None:
        if value < ref.low:
            return "below", 0.14
        return "within", 0.55

    return "unknown", None
