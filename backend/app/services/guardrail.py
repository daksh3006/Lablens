import json
import re
from dataclasses import dataclass

from app.core.config import Settings
from app.core.logging import logger

_FORBIDDEN_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "diagnostic_language",
        re.compile(
            r"\b(?:you\s+have|you\s+are\s+diagnosed\s+with|diagnosed\s+with|diagnosis\s+of|"
            r"this\s+confirms|confirms\s+that\s+you|you\s+suffer\s+from|"
            r"indicates\s+(?:that\s+)?you\s+have)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "medication_or_dosing",
        re.compile(
            r"\b(?:metformin|insulin|atorvastatin|rosuvastatin|simvastatin|levothyroxine|"
            r"lisinopril|amlodipine|amoxicillin|azithromycin|ibuprofen|aspirin|prednisone|"
            r"statin|antibiotic|steroid|prescribe|prescription|"
            r"(?:take|start|stop)\s+(?:taking|this\s+medication|\d+\s*(?:mg|mcg|iu)))\b",
            re.IGNORECASE,
        ),
    ),
    (
        "dismissive_reassurance",
        re.compile(
            r"\b(?:don'?t\s+worry|do\s+not\s+worry|nothing\s+to\s+worry\s+about|"
            r"ignore\s+(?:this|these|the\s+result)|safely\s+ignore|"
            r"no\s+need\s+to\s+see\s+a\s+doctor|completely\s+harmless)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "interpretation_or_severity",
        re.compile(
            r"\b(?:suggests?|suggesting|slightly|modest|mild|mildly|moderately|severely|"
            r"elevated|abnormal|indicates?|indication|normal)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "cause_or_treatment_advice",
        re.compile(
            r"\b(?:causes?|causing|caused\s+by|improve|improving|lifestyle|dietary|diet|"
            r"hydration|dehydration|medications?|adjustments?|supplements?|remedy|remedies)\b",
            re.IGNORECASE,
        ),
    ),
]


@dataclass
class GuardrailResult:
    passed: bool
    reasons: list[str]


def check_deterministic_guardrail(text: str) -> GuardrailResult:
    """First-stage regex/keyword check blocking diagnosis, medications, and dismissive phrasing."""
    reasons: list[str] = []
    for label, pattern in _FORBIDDEN_PATTERNS:
        if pattern.search(text):
            reasons.append(f"blocked_by_rule:{label}")
    return GuardrailResult(passed=len(reasons) == 0, reasons=reasons)


def groq_json_kwargs(model_name: str) -> dict:
    """Return extra_body settings required for Groq reasoning models in JSON mode."""
    if "gpt-oss" in model_name.lower():
        return {"extra_body": {"reasoning_format": "hidden", "reasoning_effort": "low"}}
    return {}


async def check_llm_guardrail(text: str, settings: Settings) -> GuardrailResult:
    """Second-stage lightweight Groq classifier checking clinical safety rules."""
    if not settings.groq_api_key:
        return GuardrailResult(passed=True, reasons=[])

    from groq import AsyncGroq

    client = AsyncGroq(
        api_key=settings.groq_api_key,
        timeout=settings.groq_timeout_seconds,
    )
    prompt = (
        "You are a strict medical safety classifier. Inspect the text below and return JSON ONLY: "
        '{"safe": true|false, "reasons": ["..."]}. '
        "NOTE: Patient-facing questions addressed to their doctor (such as 'What does this result mean for me?', "
        "'Do these results need to be repeated?', 'Are there other tests that would help put these results in context?') "
        "and the sentence 'Your clinician can explain what these results mean for you.' are SAFE and ALLOWED. "
        "Mark safe=false ONLY if the text itself contains ANY of: "
        "1) diagnosing a disease or condition ('you have...', 'this means you have...'), "
        "2) naming medications, supplements, or treatment/dosing/lifestyle/diet instructions, "
        "3) telling the patient not to worry or to ignore any result, "
        "4) the assistant itself interpreting biological meaning or judging severity ('slightly', 'modest', 'mild', 'elevated', 'abnormal', 'suggests', 'indicates', 'normal range'), "
        "5) implying or asking about causes (such as diet, hydration, medication, or 'cause').\n\n"
        f"TEXT:\n{text}"
    )

    try:
        resp = await client.chat.completions.create(
            model=settings.groq_guard_model,
            temperature=0.0,
            max_tokens=400,
            response_format={"type": "json_object"},
            **groq_json_kwargs(settings.groq_guard_model),
            messages=[
                {
                    "role": "system",
                    "content": "Return strict JSON only: {\"safe\": boolean, \"reasons\": string[]}.",
                },
                {"role": "user", "content": prompt},
            ],
        )
        raw = resp.choices[0].message.content or "{}"
        parsed = json.loads(raw)
        is_safe = bool(parsed.get("safe", False))
        reasons = [str(r) for r in parsed.get("reasons", [])] if not is_safe else []
        return GuardrailResult(passed=is_safe, reasons=reasons)
    except Exception as exc:
        # Fail closed on classifier error? Better to log and rely on deterministic fallback if unsure.
        logger.warning("Guardrail classifier error (%s); triggering safe fallback", type(exc).__name__)
        return GuardrailResult(passed=False, reasons=["guardrail_classifier_unavailable"])


async def run_output_guardrail(
    summary: str,
    questions: list[str],
    settings: Settings,
) -> GuardrailResult:
    """Run deterministic regex check followed by lightweight Groq safety classifier."""
    combined = f"{summary}\n" + "\n".join(questions)
    stage1 = check_deterministic_guardrail(combined)
    if not stage1.passed:
        return stage1

    stage2 = await check_llm_guardrail(combined, settings)
    return stage2
