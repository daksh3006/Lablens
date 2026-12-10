from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field

FlagStatus = Literal["within", "below", "above", "unknown"]
ReviewStatus = Literal["clinician_reviewed", "pending_clinician_review"]


class ReferenceRange(BaseModel):
    low: float | None = None
    high: float | None = None
    raw: str | None = None


class CuratedTestInfo(BaseModel):
    test_id: str
    display_name: str
    panel: str
    what_it_measures: str
    why_ordered: str
    review_status: ReviewStatus
    reviewed_by: str | None = None
    reviewed_at: str | None = None


class ParsedBiomarker(BaseModel):
    raw_name: str
    matched_test_id: str | None = None
    display_name: str
    panel: str = "General"
    value: float | None = None
    value_text: str
    unit: str | None = None
    reference_range: ReferenceRange = Field(default_factory=ReferenceRange)
    flag: FlagStatus = "unknown"
    range_position: float | None = None
    curated_info: CuratedTestInfo | None = None


class ExplanationOutput(BaseModel):
    summary: str
    questions_for_doctor: list[str] = Field(default_factory=list)
    mode: Literal["groq_hybrid", "safe_template_fallback"]
    guardrail_passed: bool
    guardrail_notes: list[str] = Field(default_factory=list)


class ReportAnalysisResponse(BaseModel):
    report_id: str
    session_token: str
    created_at: datetime
    expires_at: datetime
    ocr_engine_used: str
    is_demo: bool = False
    counts: dict[str, int]
    biomarkers: list[ParsedBiomarker]
    explanation: ExplanationOutput
    privacy: dict[str, str | bool | int]


class DeleteReceipt(BaseModel):
    report_id: str
    deleted: bool
    storage_purged: bool
    database_purged: bool
    deleted_at: datetime
    message: str


class TextAnalysisRequest(BaseModel):
    report_text: str = Field(..., min_length=10, max_length=100000)
    session_token: str | None = None
