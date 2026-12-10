import json

from app.core.config import Settings
from app.core.logging import logger
from app.models.schemas import ExplanationOutput, ParsedBiomarker
from app.services.guardrail import run_output_guardrail


def build_safe_template_explanation(
    biomarkers: list[ParsedBiomarker],
    notes: list[str] | None = None,
) -> ExplanationOutput:
    """Deterministic, clinician-safe fallback summary and question generator."""
    total = len(biomarkers)
    within_count = sum(1 for b in biomarkers if b.flag == "within")
    above_items = [b for b in biomarkers if b.flag == "above"]
    below_items = [b for b in biomarkers if b.flag == "below"]
    unknown_count = sum(1 for b in biomarkers if b.flag == "unknown")

    if total == 0:
        summary = (
            "No structured lab measurements could be confidently extracted from this file. "
            "You can try uploading a clearer scan or reviewing the original report with your clinician."
        )
        questions = [
            "Could we walk through the key values on my lab report together during my visit?"
        ]
        return ExplanationOutput(
            summary=summary,
            questions_for_doctor=questions,
            mode="safe_template_fallback",
            guardrail_passed=True,
            guardrail_notes=notes or [],
        )

    parts = [
        f"Your report includes {total} parsed lab measurement{'s' if total != 1 else ''}: "
        f"{within_count} within the report's reference range"
    ]
    if above_items:
        names = ", ".join(b.display_name for b in above_items[:4])
        parts.append(f"{len(above_items)} above range ({names})")
    if below_items:
        names = ", ".join(b.display_name for b in below_items[:4])
        parts.append(f"{len(below_items)} below range ({names})")
    if unknown_count:
        parts.append(f"{unknown_count} without a comparable numeric reference range")

    summary = (
        "; ".join(parts)
        + ". Reference ranges vary by lab and individual context, so your clinician can interpret these numbers alongside your history and symptoms."
    )

    questions: list[str] = []
    flagged = above_items + below_items
    for b in flagged[:3]:
        direction = "higher than" if b.flag == "above" else "lower than"
        questions.append(
            f"My {b.display_name} ({b.value_text} {b.unit or ''}) is {direction} the report's reference range—what factors like timing, hydration, or repeat testing should we consider?"
        )
    if len(questions) < 3:
        questions.append(
            "Looking at these results alongside my health history, are there any follow-up labs or timing details we should plan for?"
        )
    questions.append(
        "Which results matter most to track over time at future checkups?"
    )

    return ExplanationOutput(
        summary=summary,
        questions_for_doctor=questions[:4],
        mode="safe_template_fallback",
        guardrail_passed=True,
        guardrail_notes=notes or [],
    )


async def generate_hybrid_explanation(
    biomarkers: list[ParsedBiomarker],
    settings: Settings,
) -> ExplanationOutput:
    """Generate a calm summary and doctor questions via Groq, constrained by curated KB + guardrail."""
    if not biomarkers or not settings.groq_api_key:
        reason = "groq_key_not_configured" if not settings.groq_api_key else "no_biomarkers"
        return build_safe_template_explanation(biomarkers, notes=[reason])

    # Build strictly factual, PII-free payload for Groq
    structured_context = []
    for b in biomarkers:
        structured_context.append(
            {
                "test": b.display_name,
                "panel": b.panel,
                "value": b.value_text,
                "unit": b.unit,
                "reference_range": b.reference_range.raw,
                "deterministic_flag": b.flag,
                "curated_what_it_measures": (
                    b.curated_info.what_it_measures
                    if b.curated_info
                    else "Curated description not yet available for this marker."
                ),
            }
        )

    system_prompt = (
        "You are Lablens, a calm, reassuring medical report translator. "
        "You NEVER diagnose conditions, NEVER name medications or treatments, NEVER tell users to ignore results or 'don't worry', "
        "and NEVER change the deterministic_flag values ('within', 'below', 'above', 'unknown'). "
        "Use ONLY the provided deterministic_flag and curated_what_it_measures facts. "
        "Return strict JSON with keys:\n"
        '  "summary": string (2-4 calm, plain-language sentences summarizing what is within range vs outside range, encouraging clinician review),\n'
        '  "questions_for_doctor": array of 3-4 respectful, specific, non-alarmist questions the patient can ask their doctor.'
    )

    user_prompt = json.dumps({"biomarkers": structured_context}, ensure_ascii=False)

    try:
        from groq import AsyncGroq

        client = AsyncGroq(
            api_key=settings.groq_api_key,
            timeout=settings.groq_timeout_seconds,
        )
        response = await client.chat.completions.create(
            model=settings.groq_model,
            temperature=0.2,
            max_tokens=550,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        raw_json = response.choices[0].message.content or "{}"
        payload = json.loads(raw_json)
        summary = str(payload.get("summary", "")).strip()
        questions = [
            str(q).strip()
            for q in payload.get("questions_for_doctor", [])
            if str(q).strip()
        ][:5]

        if not summary or not questions:
            return build_safe_template_explanation(
                biomarkers, notes=["empty_groq_output_fallback"]
            )

        guard = await run_output_guardrail(summary, questions, settings)
        if not guard.passed:
            logger.warning("Output guardrail blocked LLM response: %s", guard.reasons)
            fallback = build_safe_template_explanation(
                biomarkers, notes=["guardrail_triggered", *guard.reasons]
            )
            fallback.guardrail_passed = False
            return fallback

        return ExplanationOutput(
            summary=summary,
            questions_for_doctor=questions,
            mode="groq_hybrid",
            guardrail_passed=True,
            guardrail_notes=[],
        )
    except Exception as exc:
        logger.warning("Groq explanation fallback (%s)", type(exc).__name__)
        return build_safe_template_explanation(
            biomarkers, notes=[f"llm_error_fallback:{type(exc).__name__}"]
        )
