import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.flagging import compute_deterministic_flag, parse_reference_range
from app.services.guardrail import check_deterministic_guardrail
from app.services.knowledge_base import load_knowledge_base
from app.services.parser import parse_lab_report, redact_pii_lines


def test_deterministic_flagging_ranges():
    between = parse_reference_range("12.0 - 15.5")
    assert compute_deterministic_flag(11.4, between)[0] == "below"
    assert compute_deterministic_flag(13.2, between)[0] == "within"
    assert compute_deterministic_flag(16.1, between)[0] == "above"

    upper_only = parse_reference_range("< 100")
    assert compute_deterministic_flag(92.0, upper_only)[0] == "within"
    assert compute_deterministic_flag(118.0, upper_only)[0] == "above"

    lower_only = parse_reference_range("> 40")
    assert compute_deterministic_flag(35.0, lower_only)[0] == "below"
    assert compute_deterministic_flag(52.0, lower_only)[0] == "within"


def test_parser_and_pii_redaction():
    _, alias_index = load_knowledge_base()
    raw = (
        "Patient Name: Jane Doe\n"
        "Phone: +91 9876543210\n"
        "Hemoglobin | 11.4 | g/dL | 12.0 - 15.5\n"
        "Glucose: 112 mg/dL (70 - 99)\n"
    )
    cleaned = redact_pii_lines(raw)
    assert "Jane Doe" not in cleaned
    assert "9876543210" not in cleaned

    items = parse_lab_report(cleaned, alias_index)
    assert len(items) == 2
    assert items[0].matched_test_id == "hemoglobin"
    assert items[0].flag == "below"
    assert items[1].matched_test_id == "glucose"
    assert items[1].flag == "above"


def test_cbc_range_before_unit_and_differentials():
    _, alias_index = load_knowledge_base()
    raw = (
        "Name Ana Betz Patient ID PAC001\n"
        "Hemoglobin 12 11.0 - 16.0 g/dL\n"
        "RBC 3.3 3.5-5.50 10^6/uL\n"
        "HCT 36 37.0-50.0 %\n"
        "LYM% 30 20-45 %\n"
        "LYM# 2 1.5-4.0 10^3/uL\n"
        "ESR 2 Up to 15 mm/hr\n"
    )
    cleaned = redact_pii_lines(raw)
    assert "Ana Betz" not in cleaned
    items = parse_lab_report(cleaned, alias_index)
    assert len(items) == 6
    by_id = {i.matched_test_id: i for i in items}
    assert by_id["rbc"].flag == "below"
    assert by_id["hematocrit"].flag == "below"
    assert by_id["lymphocytes_pct"].flag == "within"
    assert by_id["lymphocytes_abs"].flag == "within"
    assert by_id["esr"].flag == "within"


def test_report_comparison_matching_and_unit_guard():
    from app.services.comparison import compare_biomarker_lists

    _, alias_index = load_knowledge_base()
    older = parse_lab_report(
        "Hemoglobin | 10.8 | g/dL | 12.0 - 15.5\nGlucose | 118 | mg/dL | 70 - 99\n",
        alias_index,
    )
    newer = parse_lab_report(
        "Hemoglobin | 12.1 | g/dL | 12.0 - 15.5\nGlucose | 5.8 | mmol/L | 3.9 - 5.5\n",
        alias_index,
    )
    comp = compare_biomarker_lists(older, newer, "Jan", "Apr")
    assert len(comp.matched) == 1
    assert comp.matched[0].display_name == "Hemoglobin"
    assert comp.matched[0].delta == 1.3
    assert len(comp.skipped_unit_mismatch) == 1


def test_guardrail_blocks_unsafe_language():
    assert check_deterministic_guardrail("Your hemoglobin is below the range printed on your report.").passed
    assert not check_deterministic_guardrail("This means you have anemia.").passed
    assert not check_deterministic_guardrail("You should start taking metformin 500 mg.").passed
    assert not check_deterministic_guardrail("Don't worry, you can ignore this result.").passed
    for phrase in (
        "These values suggest a reduction.",
        "This is a modest change.",
        "Slightly below range.",
        "Within normal ranges.",
        "Could diet or hydration cause this?",
        "Lifestyle and dietary adjustments can improve this.",
        "Ask about medication options.",
    ):
        assert not check_deterministic_guardrail(phrase).passed, phrase


def test_api_demo_and_hard_delete():
    with TestClient(app) as client:
        res = client.post("/api/reports/demo")
        assert res.status_code == 200
        body = res.json()
        assert body["counts"]["total"] >= 10
        assert body["counts"]["below"] >= 1
        assert body["counts"]["above"] >= 1

        report_id = body["report_id"]
        token = body["session_token"]

        get_res = client.get(
            f"/api/reports/{report_id}",
            headers={"X-Session-Token": token},
        )
        assert get_res.status_code == 200

        del_res = client.delete(
            f"/api/reports/{report_id}",
            headers={"X-Session-Token": token},
        )
        assert del_res.status_code == 200
        assert del_res.json()["deleted"] is True

        after_del = client.get(
            f"/api/reports/{report_id}",
            headers={"X-Session-Token": token},
        )
        assert after_del.status_code == 404


def test_gnu_solidario_cbc_regression():
    """Verify full 18-row CBC answer key from GNU Solidario Hospital report."""
    _, alias_index = load_knowledge_base()
    raw = (
        "Name Ana Betz Patient ID PAC001\n"
        "Hemoglobin | 12 | 11.0 - 16.0 | g/dL\n"
        "RBC | 3.3 | 3.5-5.50 | 10^6/uL\n"
        "HCT | 36 | 37.0-50.0 | %\n"
        "MCV | 83 | 82-95 | fl\n"
        "MCH | 28 | 27-31 | pg\n"
        "MCHC | 33 | 32.0-36.0 | g/dL\n"
        "RDW-CV | 12 | 11.5-14.5 | %\n"
        "RDW-SD | 44 | 35-56 | fl\n"
        "WBC | 6.7 | 4.5-11 | 10^3/uL\n"
        "NEU% | 60 | 40-70 | %\n"
        "LYM% | 30 | 20-45 | %\n"
        "MON% | 8 | 2-10 | %\n"
        "EOS% | 2 | 1-6 | %\n"
        "BAS% | 0 | 0-2 | %\n"
        "LYM# | 2 | 1.5-4.0 | 10^3/uL\n"
        "GRA# | 4.7 | 2.0-7.5 | 10^3/uL\n"
        "PLT | 256 | 150-450 | 10^3/uL\n"
        "ESR | 2 | Up to 15 | mm/hr\n"
    )
    cleaned = redact_pii_lines(raw)
    assert "Ana Betz" not in cleaned
    items = parse_lab_report(cleaned, alias_index)
    assert len(items) == 18

    by_id = {item.matched_test_id: item for item in items}
    assert by_id["rbc"].flag == "below"
    assert by_id["hematocrit"].flag == "below"
    for tid in (
        "hemoglobin", "mcv", "mch", "mchc", "rdw_cv", "rdw_sd",
        "wbc", "neutrophils_pct", "lymphocytes_pct", "monocytes_pct",
        "eosinophils_pct", "basophils_pct", "lymphocytes_abs",
        "granulocytes_abs", "platelets", "esr",
    ):
        assert by_id[tid].flag == "within", f"{tid} expected within"
        assert not by_id[tid].needs_verification

    # Unit casing preserved / normalized and one-sided upper band starts from left
    assert by_id["mcv"].unit == "fL"
    assert by_id["esr"].range_position is not None and by_id["esr"].range_position <= 0.65


def test_shifted_chemistry_sanity_check_and_aliases():
    """Shifted units/ranges must trigger 'verify' instead of false above/below flags."""
    from app.services.explainer import build_safe_template_explanation

    _, alias_index = load_knowledge_base()
    raw = (
        "Calcium | 8.9 | G/DL | 0.0 - 1.0\n"
        "TOTAL BILLI | 0.35 | U/L | 6.5 - 8.2\n"
        "TOTAL PROT | 7.5 | g/dL | 3.4 - 4.3\n"
        "ALK PHOS | 118 | U/L | 15 - 37\n"
        "GOT (AST) | 29 | U/L | 15 - 37\n"
        "GPT (ALT) | 33 | MG/DL | 1.7 - 2.6\n"
        "TRIGLYCERI | 140 | MG/DL | < 150\n"
    )
    items = parse_lab_report(raw, alias_index)
    by_id = {item.matched_test_id: item for item in items}

    for shifted_id in ("calcium", "bilirubin_total", "total_protein", "alp", "alt"):
        assert by_id[shifted_id].flag == "verify", f"{shifted_id} should be marked verify"
        assert by_id[shifted_id].needs_verification is True
        assert by_id[shifted_id].curated_info is not None

    assert by_id["ast"].flag == "within"
    assert by_id["triglycerides"].flag == "within"
    assert by_id["triglycerides"].panel == "Lipid Panel"
    assert by_id["triglycerides"].unit == "mg/dL"

    expl = build_safe_template_explanation(items)
    assert "Please verify" in expl.summary
    assert "hydration" not in expl.summary.lower()
    assert all("hydration" not in q.lower() for q in expl.questions_for_doctor)


def test_workplace_general_chemistry_and_lipids_regression():
    """Verify full 23-row Workplace General chemistry & coronary risk report."""
    from app.services.parser import count_candidate_lab_rows

    _, alias_index = load_knowledge_base()
    raw = (
        "PATIENT NAME: SMITH, JOHN\n"
        "ACCOUNT NUMBER: Q000064329527\n"
        "CHEMISTRY\n"
        "TEST 09/20/00\n"
        "NAME 10:10 UNITS NORMAL VALUES\n"
        "SODIUM 134L MMOL/L 136-146\n"
        "POTASSIUM 4.9H MMOL/L 3.8-4.8\n"
        "CHLORIDE 102 MMOL/L 98-108\n"
        "TOTAL CO2 25.4 MMOL/L 24-32\n"
        "GLUCOSE 151H MG/DL 70-110\n"
        "BUN 30H MG/DL 7-22\n"
        "CALC OSMO 277 MOSM/KG 275-295\n"
        "CREATININE 1.4 MG/DL 0.4-1.5\n"
        "B/C RATIO 21H 6-20\n"
        "CALCIUM 8.9 MG/DL 8.7-10.2\n"
        "TOTAL BILI 0.35 MG/DL 0.0-1.0\n"
        "TOTAL PROT 7.5 G/DL 6.5-8.2\n"
        "ALBUMIN 3.0L G/DL 3.4-4.3\n"
        "ALK PHOS 118 U/L 50-136\n"
        "GOT (AST) 29 U/L 15-37\n"
        "GPT (ALT) 33 U/L 30-65\n"
        "MAGNESIUM 2.1 MG/DL 1.7-2.6\n"
        "CORONARY RISK PROFILE\n"
        "CHOLESTERO 138 MG/DL <200\n"
        "TRIGLYCERI 58 MG/DL 30-200\n"
        "HDL CHOL 43 MG/DL 32-72\n"
        "VLDL CHOL 12 MG/DL <40\n"
        "LDL CHOL 83 MG/DL <130\n"
        "RISK RATIO 3.21\n"
        "=1=\n"
        "COMMENTS :\n"
        "=1=: FEMALE RATIO MALE RATIO RISK\n"
        "3.27 3.43 1/2 AVERAGE\n"
    )
    cleaned = redact_pii_lines(raw)
    assert "SMITH" not in cleaned
    items = parse_lab_report(cleaned, alias_index)
    assert len(items) == 23
    assert count_candidate_lab_rows(cleaned) == 23

    by_id = {item.matched_test_id: item for item in items}
    assert by_id["sodium"].flag == "below" and by_id["sodium"].printed_flag == "L"
    assert by_id["potassium"].flag == "above" and by_id["potassium"].printed_flag == "H"
    assert by_id["glucose"].flag == "above" and by_id["glucose"].printed_flag == "H"
    assert by_id["bun"].flag == "above" and by_id["bun"].printed_flag == "H"
    assert by_id["bun_creatinine_ratio"].flag == "above" and by_id["bun_creatinine_ratio"].printed_flag == "H"
    assert by_id["albumin"].flag == "below" and by_id["albumin"].printed_flag == "L"

    for tid in (
        "chloride", "bicarbonate", "calculated_osmolality", "creatinine",
        "calcium", "bilirubin_total", "total_protein", "alp", "ast", "alt",
        "magnesium", "total_cholesterol", "triglycerides", "hdl", "vldl", "ldl",
    ):
        assert by_id[tid].flag == "within", f"{tid} expected within"
        assert not by_id[tid].needs_verification

    assert by_id["vldl"].value == 12.0
    assert by_id["ldl"].value == 83.0
    assert by_id["calculated_osmolality"].unit == "mOsm/kg"
    assert by_id["triglycerides"].panel == "Lipid Panel"
    assert by_id["risk_ratio"].flag == "unknown"


def test_printed_hl_flag_disagreement_triggers_verify():
    _, alias_index = load_knowledge_base()
    items = parse_lab_report("SODIUM 140H MMOL/L 136-146\n", alias_index)
    assert len(items) == 1
    assert items[0].flag == "verify"
    assert items[0].needs_verification is True


def test_unflagged_outlier_and_unitless_ratio_trigger_verify():
    _, alias_index = load_knowledge_base()
    raw = (
        "SODIUM 134L MMOL/L 136-146\n"
        "GOT (AST) 29 U/L 30-65\n"
        "B/C RATIO 21H MG/DL 8.7-10.2\n"
    )
    items = parse_lab_report(raw, alias_index)
    by_id = {item.matched_test_id: item for item in items}

    assert by_id["sodium"].flag == "below"
    assert by_id["ast"].flag == "verify"
    assert by_id["ast"].needs_verification is True
    assert by_id["bun_creatinine_ratio"].flag == "verify"
    assert by_id["bun_creatinine_ratio"].needs_verification is True


def test_section_shift_magnesium_and_dual_merge_and_summary():
    """Verify Magnesium missing-range section-shift rule, dual-OCR merge, and surfaced H/L flags."""
    from app.services.explainer import build_safe_template_explanation
    from app.services.parser import merge_dual_ocr_results

    _, alias_index = load_knowledge_base()
    shifted_raw = (
        "CHEMISTRY\n"
        "SODIUM 134L MMOL/L 136-146\n"
        "B/C RATIO 21H MG/DL 8.7-10.2\n"
        "CALCIUM 8.9 G/DL 0.0-1.0\n"
        "ALBUMIN 3.0L G/DL 3.4-4.3\n"
        "MAGNESIUM 2.1\n"
        "CORONARY RISK PROFILE\n"
        "RISK RATIO 3.21\n"
    )
    items = parse_lab_report(shifted_raw, alias_index)
    by_id = {item.matched_test_id: item for item in items}
    # Magnesium in shifted CHEMISTRY becomes verify; Risk Ratio in unshifted CORONARY RISK PROFILE stays unknown
    assert by_id["magnesium"].flag == "verify"
    assert by_id["risk_ratio"].flag == "unknown"

    expl = build_safe_template_explanation(items)
    assert "Magnesium" in expl.summary
    assert "The report itself marks BUN / Creatinine Ratio with H." in expl.summary

    # Dual-OCR merge: noisy unit in primary gets cleaned by valid unit in secondary,
    # while value/range disagreement triggers Verify.
    tess = parse_lab_report("RBC 3.3 107 Gul 3.5-5.50\nGLUCOSE 151H MG/DL 70-110\n", alias_index)
    vis = parse_lab_report("RBC 3.3 10^6/uL 3.5-5.50\nGLUCOSE 115 MG/DL 70-110\n", alias_index)
    merged = merge_dual_ocr_results(tess, vis)
    m_by_id = {item.matched_test_id: item for item in merged}
    assert m_by_id["rbc"].flag == "below"
    assert m_by_id["rbc"].unit == "10^6/uL"
    assert m_by_id["glucose"].flag == "verify"


def test_guru_pathology_haemogram_23_rows_and_units():
    """Verify Guru Pathology Lab 23-row haemogram parses all units, negative numbers, MCHC, and abs counts."""
    from app.services.parser import count_candidate_lab_rows

    _, alias_index = load_knowledge_base()
    raw = (
        "Name of Patient : Mr. Ramesh Mehta\n"
        "A-12, Shrenik Park, Akota, Vadodara, Gujarat, India.\n"
        "HEMATOLOGY\n"
        "COMPLETE HAEMOGRAM TEST\n"
        "Hemoglobin 15 g/dL 13-18\n"
        "Total Red Blood Cell (RBC) 5.5 10^6 /µL 4.0-5.40\n"
        "Packed Cell Volum (HCT) 32 % 33-57\n"
        "Mean Corpuscular Volume (MCV) 58.18 fL 80-96\n"
        "Mean Corpuscular Hemoglobin (MCH) 27.27 fL 27.5-33.2\n"
        "Mean Corpuscular Hemoglobin 46.88 g/dL 29.4-34.5\n"
        "Red Cell Distribution Width (RDW-CV) 14 % 12-15\n"
        "Total Leucocytes Count 10500 10^9 /L 4000-11000\n"
        "Neutrophil Percentage 65.3 % 40-75\n"
        "Lymphocyte Percentage 55.2 % 16-44\n"
        "Eosinophils Percentage 3 % 0-7\n"
        "Monocytes Percentage -23.5 % 2-10\n"
        "Basophils Percentage 1 % 0-1\n"
        "Neutrophil - Absolute Count 6856.5 /cu.mm 2000-7000\n"
        "Lymphocyte - Absolute Count 5796 /cu.mm 1800-4200\n"
        "Eosinophils - Absolute Count 315 /cu.mm 20-500\n"
        "Monocytes - Absolute Count -2467.5 /cu.mm 200-1000\n"
        "Basophils - Absolute Count 105 10^3cells/uL 0-0.2\n"
        "Platelet Count 4.5 10^6 /µL 1.5-4.5\n"
        "Mean Platelet Volume (MPV) 6 fL 6-12\n"
        "Blood Morphology 12.4 % 15.5-18.3\n"
        "Platelet Distribution Width (PDW) 18 % 15.5-18.3\n"
        "Plateletcrit (PCT) 0.32 % 0.12 - 0.37\n"
        "RBC Morphology Hypo++, Micro++, Aniso+\n"
    )
    cleaned = redact_pii_lines(raw)
    items = parse_lab_report(cleaned, alias_index)
    assert len(items) == 23
    assert count_candidate_lab_rows(cleaned) == 23

    by_id = {item.matched_test_id: item for item in items}
    assert by_id["rbc"].unit == "10^6/µL" and by_id["rbc"].flag == "above"
    assert by_id["mch"].value == 27.27 and by_id["mch"].flag == "below"
    assert by_id["mchc"].value == 46.88 and by_id["mchc"].flag == "above"
    assert by_id["wbc"].unit == "10^9/L" and by_id["wbc"].flag == "within"
    assert by_id["neutrophils_abs"].unit == "/cu.mm"
    assert by_id["eosinophils_abs"].value == 315.0 and by_id["eosinophils_abs"].flag == "within"
    assert by_id["monocytes_abs"].value == -2467.5 and by_id["monocytes_abs"].flag == "below"
    assert by_id["basophils_abs"].value == 105.0 and by_id["basophils_abs"].flag == "above"
    assert by_id["basophils_abs"].unit == "10^3 cells/uL"
    assert by_id["monocytes_pct"].value == -23.5 and by_id["monocytes_pct"].flag == "below"
    assert by_id["mpv"].flag == "within"
    assert by_id["pdw"].flag == "within"
    assert by_id["plateletcrit"].flag == "within"
