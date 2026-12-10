export type FlagStatus = "within" | "below" | "above" | "unknown";
export type ReviewStatus = "clinician_reviewed" | "pending_clinician_review";

export interface ReferenceRange {
  low: number | null;
  high: number | null;
  raw: string | null;
}

export interface CuratedTestInfo {
  test_id: string;
  display_name: string;
  panel: string;
  what_it_measures: string;
  why_ordered: string;
  review_status: ReviewStatus;
  reviewed_by: string | null;
  reviewed_at: string | null;
}

export interface ParsedBiomarker {
  raw_name: string;
  matched_test_id: string | null;
  display_name: string;
  panel: string;
  value: number | null;
  value_text: string;
  unit: string | null;
  reference_range: ReferenceRange;
  flag: FlagStatus;
  range_position: number | null;
  curated_info: CuratedTestInfo | null;
}

export interface ExplanationOutput {
  summary: string;
  questions_for_doctor: string[];
  mode: "groq_hybrid" | "safe_template_fallback";
  guardrail_passed: boolean;
  guardrail_notes: string[];
}

export interface ReportAnalysisResponse {
  report_id: string;
  session_token: string;
  created_at: string;
  expires_at: string;
  ocr_engine_used: string;
  is_demo: boolean;
  counts: {
    total: number;
    within: number;
    below: number;
    above: number;
    unknown: number;
  };
  biomarkers: ParsedBiomarker[];
  explanation: ExplanationOutput;
  privacy: {
    session_only_mode: boolean;
    auto_purge_hours: number;
    expires_at: string;
    llm_vendor: string;
    ocr_mode: string;
    third_party_analytics: boolean;
    contact_email: string;
  };
}

export interface DeleteReceipt {
  report_id: string;
  deleted: boolean;
  storage_purged: boolean;
  database_purged: boolean;
  deleted_at: string;
  message: string;
}
