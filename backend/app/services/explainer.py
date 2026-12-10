import json

from app.core.config import Settings
from app.core.logging import logger
from app.models.schemas import ExplanationOutput, ParsedBiomarker
from app.services.guardrail import groq_json_kwargs, run_output_guardrail

SUPPORTED_LANGUAGES: dict[str, str] = {
    "en": "English",
    "hi": "Hindi",
    "gu": "Gujarati",
    "es": "Spanish",
    "fr": "French",
}

_LOCALIZED_EMPTY = {
    "en": (
        "No structured lab measurements could be confidently extracted from this file. "
        "You can try uploading a clearer scan or reviewing the original report with your clinician.",
        ["Could we walk through the key values on my lab report together during my visit?"],
    ),
    "hi": (
        "इस फ़ाइल से कोई स्पष्ट लैब मान नहीं निकाले जा सके। कृपया अधिक स्पष्ट स्कैन अपलोड करें या अपनी मूल रिपोर्ट अपने डॉक्टर के साथ देखें।",
        ["क्या हम मेरी जांच के दौरान इस रिपोर्ट के मुख्य मानों को साथ में देख सकते हैं?"],
    ),
    "gu": (
        "આ ફાઇલમાંથી સ્પષ્ટ લેબ મૂલ્યો વાંચી શકાયા નથી. કૃપા કરીને વધુ સ્પષ્ટ સ્કેન અપલોડ કરો અથવા તમારી મૂળ રિપોર્ટ તમારા ડૉક્ટર સાથે જુઓ.",
        ["શું આપણે મારી મુલાકાત દરમિયાન આ લેબ રિપોર્ટના મુખ્ય મૂલ્યો સાથે મળીને જોઈ શકીએ?"],
    ),
    "es": (
        "No se pudieron extraer valores de laboratorio claros de este archivo. Prueba subir una imagen más nítida o revisa el informe original con tu médico.",
        ["¿Podemos revisar juntos los valores principales de mi informe durante la consulta?"],
    ),
    "fr": (
        "Aucune mesure de laboratoire claire n'a pu être extraite de ce fichier. Essayez une image plus nette ou consultez le rapport original avec votre médecin.",
        ["Pouvons-nous passer en revue les valeurs principales de ce bilan lors de ma consultation ?"],
    ),
}

_LOCALIZED_FALLBACK_NOTE = {
    "hi": "आपकी रिपोर्ट में {total} जांच मान मिले हैं: {within} सामान्य सीमा के भीतर, {above} सीमा से ऊपर, और {below} सीमा से नीचे हैं। संदर्भ सीमाएं प्रयोगशाला के अनुसार बदलती हैं, इसलिए अपने डॉक्टर से इन परिणामों पर चर्चा करें।",
    "gu": "તમારી રિપોર્ટમાં {total} તપાસ મૂલ્યો મળ્યા છે: {within} સામાન્ય મર્યાદામાં, {above} મર્યાદાથી ઉપર, અને {below} મર્યાદાથી નીચે છે. સંદર્ભ મર્યાદાઓ લેબ પ્રમાણે બદલાય છે, તેથી તમારા ડૉક્ટર સાથે આ પરિણામોની ચર્ચા કરો.",
    "es": "Tu informe incluye {total} mediciones: {within} dentro del rango de referencia, {above} por encima y {below} por debajo. Los rangos varían según el laboratorio; comenta estos resultados con tu médico.",
    "fr": "Votre bilan comprend {total} mesures : {within} dans l'intervalle de référence, {above} au-dessus et {below} en dessous. Les valeurs de référence varient selon le laboratoire ; discutez-en avec votre médecin.",
}

_LOCALIZED_FALLBACK_QS = {
    "hi": [
        "मेरी रिपोर्ट में जो मान सामान्य सीमा से बाहर हैं, क्या उनकी दोबारा जांच कराने की आवश्यकता है और कब?",
        "मेरे स्वास्थ्य इतिहास को देखते हुए, क्या मुझे किसी अतिरिक्त जांच या फॉलो-अप की आवश्यकता है?",
        "भविष्य की जांच में किन परिणामों पर सबसे अधिक ध्यान देना चाहिए?",
    ],
    "gu": [
        "મારી રિપોર્ટમાં જે મૂલ્યો સામાન્ય મર્યાદાથી બહાર છે, શું તેની ફરીથી તપાસ કરાવવાની જરૂર છે અને ક્યારે?",
        "મારા આરોગ્ય ઇતિહાસને ધ્યાનમાં રાખીને, શું કોઈ વધુ તપાસ કે ફોલો-અપની જરૂર છે?",
        "ભવિષ્યના ચેકઅપમાં કયા પરિણામો પર ખાસ ધ્યાન આપવું જોઈએ?",
    ],
    "es": [
        "Para cada valor fuera del rango impreso en mi informe, ¿es necesario repetir el análisis y cuándo?",
        "Teniendo en cuenta mi historial médico, ¿necesitamos algún análisis de seguimiento?",
        "¿Qué resultados es más importante vigilar en futuros controles?",
    ],
    "fr": [
        "Pour chaque valeur située hors de l'intervalle imprimé sur mon bilan, faut-il la recontrôler et à quel moment ?",
        "Au vu de mes antécédents, des examens complémentaires sont-ils utiles ?",
        "Quelles mesures est-il le plus important de suivre lors des prochains bilans ?",
    ],
}


def _format_name_list(names: list[str], limit: int = 10) -> str:
    """Format test names cleanly, appending 'and N other(s)' instead of silently truncating."""
    if len(names) <= limit:
        return ", ".join(names)
    remaining = len(names) - limit
    return f"{', '.join(names[:limit])}, and {remaining} other{'s' if remaining != 1 else ''}"


def build_safe_template_explanation(
    biomarkers: list[ParsedBiomarker],
    notes: list[str] | None = None,
    language: str = "en",
) -> ExplanationOutput:
    """Deterministic, clinician-safe fallback summary and question generator."""
    lang = language if language in SUPPORTED_LANGUAGES else "en"
    total = len(biomarkers)
    within_count = sum(1 for b in biomarkers if b.flag == "within")
    above_items = [b for b in biomarkers if b.flag == "above"]
    below_items = [b for b in biomarkers if b.flag == "below"]
    verify_items = [b for b in biomarkers if b.flag == "verify"]
    unknown_count = sum(1 for b in biomarkers if b.flag == "unknown")

    if total == 0:
        summary, questions = _LOCALIZED_EMPTY[lang]
        return ExplanationOutput(
            summary=summary,
            questions_for_doctor=questions,
            language=lang,
            mode="safe_template_fallback",
            guardrail_passed=True,
            guardrail_notes=notes or [],
        )

    if lang != "en" and lang in _LOCALIZED_FALLBACK_NOTE:
        summary = _LOCALIZED_FALLBACK_NOTE[lang].format(
            total=total,
            within=within_count,
            above=len(above_items),
            below=len(below_items),
        )
        questions = list(_LOCALIZED_FALLBACK_QS[lang])
        if verify_items:
            vnames = ", ".join(b.display_name for b in verify_items[:5])
            summary += f" Note: {len(verify_items)} row(s) ({vnames}) were marked 'Please verify' because of unusual units or ranges—please compare them with your printed report."
        return ExplanationOutput(
            summary=summary,
            questions_for_doctor=questions,
            language=lang,
            mode="safe_template_fallback",
            guardrail_passed=True,
            guardrail_notes=notes or [],
        )

    sentences: list[str] = [
        f"Your report lists {total} test{'s' if total != 1 else ''}. "
        f"{within_count} {'is' if within_count == 1 else 'are'} within the ranges printed on the report."
    ]
    if above_items:
        names = _format_name_list([b.display_name for b in above_items], limit=10)
        sentences.append(f"{names} {'is' if len(above_items) == 1 else 'are'} above the ranges printed on the report.")
    if below_items:
        names = _format_name_list([b.display_name for b in below_items], limit=10)
        sentences.append(f"{names} {'is' if len(below_items) == 1 else 'are'} below the ranges printed on the report.")
    if unknown_count:
        sentences.append(f"{unknown_count} {'has' if unknown_count == 1 else 'have'} no comparable numeric range listed on the report.")
    if verify_items:
        vnames = _format_name_list([b.display_name for b in verify_items], limit=10)
        sentences.append(
            f"Please verify {vnames} against your original paper report—the extracted unit or range looked unusual and was excluded from the above/below counts."
        )
        flagged_verify = [b for b in verify_items if b.printed_flag]
        if flagged_verify:
            marks = ", ".join(f"{b.display_name} with {b.printed_flag}" for b in flagged_verify)
            sentences.append(f"The report itself marks {marks}.")
    sentences.append("Your clinician can explain what these results mean for you.")
    summary = " ".join(sentences)

    questions: list[str] = []
    flagged = above_items + below_items
    for b in flagged:
        direction = "above" if b.flag == "above" else "below"
        val_display = f"{b.value_text} {b.unit}".strip() if b.unit else b.value_text
        questions.append(
            f"My {b.display_name} ({val_display}) is {direction} the range printed on my report. What does this result mean for me?"
        )
    if verify_items:
        vnames = _format_name_list([b.display_name for b in verify_items], limit=10)
        questions.append(
            f"Could we confirm the printed values and units on my original report for {vnames}?"
        )
    questions.extend(
        [
            "Do these results need to be repeated, and if so, when?",
            "Are there other tests that would help put these results in context?",
            "Which of these results should I keep track of over time?",
            "How do these compare with my previous results, if I have them?",
        ]
    )

    return ExplanationOutput(
        summary=summary,
        questions_for_doctor=questions[:12],
        language=lang,
        mode="safe_template_fallback",
        guardrail_passed=True,
        guardrail_notes=notes or [],
    )


def build_partial_extraction_explanation(
    parsed_count: int,
    candidate_count: int,
    language: str = "en",
) -> ExplanationOutput:
    """Withhold summary generation when some lab rows could not be read reliably."""
    lang = language if language in SUPPORTED_LANGUAGES else "en"
    summary = (
        f"Some rows could not be read ({parsed_count} of {candidate_count} detected rows parsed). "
        "To avoid showing an incomplete summary, please review every row below against your original printed report."
    )
    questions = [
        "Could we review the printed results on my original paper report together during my visit?",
        "Do any of these results need to be repeated, and if so, when?",
        "Which of these results should I keep track of over time?",
    ]
    return ExplanationOutput(
        summary=summary,
        questions_for_doctor=questions,
        language=lang,
        mode="safe_template_fallback",
        guardrail_passed=True,
        guardrail_notes=["partial_extraction_withheld"],
    )


async def generate_hybrid_explanation(
    biomarkers: list[ParsedBiomarker],
    settings: Settings,
    language: str = "en",
) -> ExplanationOutput:
    """Generate a calm summary and doctor questions via Groq, constrained by curated KB + guardrail."""
    lang_code = language if language in SUPPORTED_LANGUAGES else "en"
    lang_name = SUPPORTED_LANGUAGES[lang_code]

    if not biomarkers or not settings.groq_api_key:
        reason = "groq_key_not_configured" if not settings.groq_api_key else "no_biomarkers"
        return build_safe_template_explanation(biomarkers, notes=[reason], language=lang_code)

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
                "printed_flag": b.printed_flag,
                "needs_verification": b.needs_verification,
                "verification_reason": b.verification_reason,
                "curated_what_it_measures": (
                    b.curated_info.what_it_measures
                    if b.curated_info
                    else "Curated description not yet available for this marker."
                ),
                "curated_why_ordered": (
                    b.curated_info.why_ordered if b.curated_info else ""
                ),
            }
        )

    translate_instruction = (
        ""
        if lang_code == "en"
        else (
            f'  "translated_what_it_measures": object mapping each exact "test" name to a faithful, plain-language {lang_name} translation of its curated_what_it_measures text,\n'
            f'  "translated_why_ordered": object mapping each exact "test" name to a faithful {lang_name} translation of its curated_why_ordered text (when non-empty).\n'
        )
    )

    system_prompt = (
        "You are Lablens, a calm, strictly neutral medical report assistant. "
        "You NEVER diagnose conditions, NEVER interpret biological meaning, NEVER judge severity "
        "(never use words like 'slightly', 'modest', 'mild', 'elevated', 'abnormal', 'suggest', 'indicate'), "
        "NEVER name medications or treatments, NEVER mention or ask about causes (never use words like 'cause', 'diet', 'dietary', 'lifestyle', 'hydration', 'medication', 'improve'), "
        "NEVER tell users to ignore results or 'don't worry', and NEVER change deterministic_flag values ('within', 'below', 'above', 'unknown', 'verify'). "
        "ALWAYS say 'ranges printed on the report' (never say 'normal ranges' or 'normal'). "
        "Any item with deterministic_flag == 'verify' (needs_verification=true) MUST NOT be described as high or low; instead, name all such rows (or state 'and N others') and ask the user to double-check them against the original printed report. If any 'verify' row has a printed_flag (e.g. 'H' or 'L'), explicitly state that the report itself marks that test with that flag. "
        "Use ONLY the provided counts, deterministic_flag, and curated_what_it_measures facts. "
        f"ALL output text MUST be written naturally in {lang_name}. "
        "Return strict JSON with keys:\n"
        f'  "summary": string (2-4 concise, factual sentences in {lang_name} stating ONLY the total test count, how many are within vs above vs below the ranges printed on the report, a verification notice if any rows are flagged verify, and ending with "Your clinician can explain what these results mean for you."),\n'
        f'  "questions_for_doctor": array of 4-6 strictly neutral questions in {lang_name} covering EVERY biomarker whose deterministic_flag is "above" or "below" (e.g., asking what the result means for the patient, whether it needs to be repeated and when, what other tests would put it in context, which results to track over time, and how they compare with previous results)'
        + (",\n" + translate_instruction if translate_instruction else ".")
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
            max_tokens=2200 if lang_code != "en" else 900,
            response_format={"type": "json_object"},
            **groq_json_kwargs(settings.groq_model),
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
        ][:12]

        if not summary or not questions:
            return build_safe_template_explanation(
                biomarkers, notes=["empty_groq_output_fallback"], language=lang_code
            )

        guard = await run_output_guardrail(summary, questions, settings)
        if not guard.passed:
            logger.warning("Output guardrail blocked LLM response: %s", guard.reasons)
            fallback = build_safe_template_explanation(
                biomarkers, notes=["guardrail_triggered", *guard.reasons], language=lang_code
            )
            fallback.guardrail_passed = False
            return fallback

        if lang_code == "en":
            for b in biomarkers:
                b.localized_what_it_measures = None
                b.localized_why_ordered = None
        else:
            t_measures = payload.get("translated_what_it_measures")
            t_why = payload.get("translated_why_ordered")
            for b in biomarkers:
                if isinstance(t_measures, dict):
                    val = t_measures.get(b.display_name)
                    b.localized_what_it_measures = (
                        val.strip() if isinstance(val, str) and val.strip() else None
                    )
                if isinstance(t_why, dict):
                    wval = t_why.get(b.display_name)
                    b.localized_why_ordered = (
                        wval.strip() if isinstance(wval, str) and wval.strip() else None
                    )

        return ExplanationOutput(
            summary=summary,
            questions_for_doctor=questions,
            language=lang_code,
            mode="groq_hybrid",
            guardrail_passed=True,
            guardrail_notes=[],
        )
    except Exception as exc:
        logger.warning("Groq explanation fallback (%s)", type(exc).__name__)
        return build_safe_template_explanation(
            biomarkers,
            notes=[f"llm_error_fallback:{type(exc).__name__}"],
            language=lang_code,
        )


async def translate_comparison_summary(
    summary: str,
    questions: list[str],
    settings: Settings,
    language: str,
) -> tuple[str, list[str]]:
    """Translate a deterministic comparison summary + questions into the requested language."""
    lang_code = language if language in SUPPORTED_LANGUAGES else "en"
    if lang_code == "en" or not settings.groq_api_key:
        return summary, questions

    lang_name = SUPPORTED_LANGUAGES[lang_code]
    try:
        from groq import AsyncGroq

        client = AsyncGroq(
            api_key=settings.groq_api_key,
            timeout=settings.groq_timeout_seconds,
        )
        resp = await client.chat.completions.create(
            model=settings.groq_model,
            temperature=0.1,
            max_tokens=1000,
            response_format={"type": "json_object"},
            **groq_json_kwargs(settings.groq_model),
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"Faithfully translate the JSON fields 'summary' and 'questions' into calm, natural {lang_name}. "
                        "Preserve all numbers and units exactly. Do NOT add diagnoses or treatment advice. "
                        'Return strict JSON: {"summary": string, "questions": string[]}.'
                    ),
                },
                {
                    "role": "user",
                    "content": json.dumps(
                        {"summary": summary, "questions": questions},
                        ensure_ascii=False,
                    ),
                },
            ],
        )
        parsed = json.loads(resp.choices[0].message.content or "{}")
        new_summary = str(parsed.get("summary", "")).strip() or summary
        new_qs = [
            str(q).strip() for q in parsed.get("questions", []) if str(q).strip()
        ] or questions
        guard = await run_output_guardrail(new_summary, new_qs, settings)
        if not guard.passed:
            return summary, questions
        return new_summary, new_qs
    except Exception:
        return summary, questions
