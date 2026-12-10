export type FlagStatus = "within" | "below" | "above" | "unknown" | "verify";
export type ReviewStatus = "clinician_reviewed" | "pending_clinician_review";
export type LanguageCode = "en" | "hi" | "gu" | "es" | "fr";

export const LANGUAGE_OPTIONS: { code: LanguageCode; label: string; speechLang: string }[] = [
  { code: "en", label: "English", speechLang: "en-US" },
  { code: "hi", label: "हिन्दी (Hindi)", speechLang: "hi-IN" },
  { code: "gu", label: "ગુજરાતી (Gujarati)", speechLang: "gu-IN" },
  { code: "es", label: "Español", speechLang: "es-ES" },
  { code: "fr", label: "Français", speechLang: "fr-FR" },
];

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
  printed_flag?: string | null;
  range_position: number | null;
  raw_line?: string | null;
  needs_verification?: boolean;
  verification_reason?: string | null;
  curated_info: CuratedTestInfo | null;
  localized_what_it_measures?: string | null;
  localized_why_ordered?: string | null;
}

export interface ExplanationOutput {
  summary: string;
  questions_for_doctor: string[];
  language: string;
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
  language: string;
  is_demo: boolean;
  counts: {
    total: number;
    within: number;
    below: number;
    above: number;
    unknown: number;
    verify?: number;
  };
  biomarkers: ParsedBiomarker[];
  explanation: ExplanationOutput;
  extraction_warning?: string | null;
  candidate_row_count?: number | null;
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

export interface ComparedBiomarker {
  display_name: string;
  panel: string;
  unit: string | null;
  older_value: number;
  older_value_text: string;
  older_flag: FlagStatus;
  newer_value: number;
  newer_value_text: string;
  newer_flag: FlagStatus;
  delta: number;
  percent_change: number | null;
  reference_range: ReferenceRange;
  trend: "increased" | "decreased" | "unchanged";
}

export interface ComparisonResponse {
  older_label: string;
  newer_label: string;
  language: string;
  matched: ComparedBiomarker[];
  skipped_unit_mismatch: string[];
  summary: string;
  questions_for_doctor: string[];
}
