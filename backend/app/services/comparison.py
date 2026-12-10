import re

from app.models.schemas import ComparedBiomarker, ComparisonResponse, ParsedBiomarker
from app.services.knowledge_base import normalize_test_key


def _norm_unit(unit: str | None) -> str:
    if not unit:
        return ""
    return re.sub(r"\s+", "", unit.lower().replace("μ", "u").replace("µ", "u"))


def _match_key(item: ParsedBiomarker) -> str:
    return item.matched_test_id or normalize_test_key(item.display_name)


def compare_biomarker_lists(
    older: list[ParsedBiomarker],
    newer: list[ParsedBiomarker],
    older_label: str,
    newer_label: str,
    language: str = "en",
) -> ComparisonResponse:
    """Deterministically compare two lab reports where test names and units match."""
    older_map: dict[str, ParsedBiomarker] = {}
    for b in older:
        if b.value is not None:
            older_map.setdefault(_match_key(b), b)

    matched: list[ComparedBiomarker] = []
    skipped_unit_mismatch: list[str] = []

    for b_new in newer:
        if b_new.value is None:
            continue
        key = _match_key(b_new)
        b_old = older_map.get(key)
        if not b_old or b_old.value is None:
            continue

        u_old = _norm_unit(b_old.unit)
        u_new = _norm_unit(b_new.unit)
        if u_old != u_new:
            skipped_unit_mismatch.append(
                f"{b_new.display_name} ({b_old.unit or 'no unit'} vs {b_new.unit or 'no unit'})"
            )
            continue

        delta = round(b_new.value - b_old.value, 3)
        pct = (
            round((delta / b_old.value) * 100, 1)
            if b_old.value != 0
            else None
        )
        if abs(delta) < 1e-6:
            trend = "unchanged"
        elif delta > 0:
            trend = "increased"
        else:
            trend = "decreased"

        matched.append(
            ComparedBiomarker(
                display_name=b_new.display_name,
                panel=b_new.panel,
                unit=b_new.unit or b_old.unit,
                older_value=b_old.value,
                older_value_text=b_old.value_text,
                older_flag=b_old.flag,
                newer_value=b_new.value,
                newer_value_text=b_new.value_text,
                newer_flag=b_new.flag,
                delta=delta,
                percent_change=pct,
                reference_range=(
                    b_new.reference_range
                    if b_new.reference_range.raw
                    else b_old.reference_range
                ),
                trend=trend,
            )
        )

    changed = [m for m in matched if m.trend != "unchanged"]
    shifted_to_within = [
        m for m in matched if m.older_flag != "within" and m.newer_flag == "within"
    ]
    shifted_outside = [
        m for m in matched if m.older_flag == "within" and m.newer_flag != "within"
    ]

    if not matched:
        summary = (
            "No matching tests with identical units were found between these two reports. "
            "Confirm both reports share test names and units before comparing trends with your clinician."
        )
    else:
        notes = [
            f"Matched {len(matched)} test{'s' if len(matched) != 1 else ''} with identical units between {older_label} and {newer_label}."
        ]
        if shifted_to_within:
            notes.append(
                f"{len(shifted_to_within)} moved into reference range ("
                + ", ".join(m.display_name for m in shifted_to_within[:3])
                + ")."
            )
        if shifted_outside:
            notes.append(
                f"{len(shifted_outside)} moved outside reference range ("
                + ", ".join(m.display_name for m in shifted_outside[:3])
                + ")."
            )
        elif changed:
            notes.append(f"{len(changed)} value{'s' if len(changed) != 1 else ''} changed since the earlier report.")
        notes.append("Reference ranges vary by lab—review these changes alongside your clinical context with your clinician.")
        summary = " ".join(notes)

    questions: list[str] = []
    for m in (shifted_outside + shifted_to_within + changed)[:3]:
        sign = "+" if m.delta > 0 else ""
        questions.append(
            f"My {m.display_name} shifted from {m.older_value_text} to {m.newer_value_text} {m.unit or ''} ({sign}{m.delta})—is this trend meaningful in my health context?"
        )
    if not questions:
        questions.append("Do these stable results suggest keeping the same follow-up schedule?")

    return ComparisonResponse(
        older_label=older_label,
        newer_label=newer_label,
        language=language,
        matched=matched,
        skipped_unit_mismatch=skipped_unit_mismatch,
        summary=summary,
        questions_for_doctor=questions,
    )
