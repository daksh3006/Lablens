from datetime import datetime, timezone

from sqlalchemy import DateTime, JSON, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class CuratedTestRow(Base):
    """Clinician-curated knowledge base table (Postgres/Supabase)."""

    __tablename__ = "curated_tests"

    test_id: Mapped[str] = mapped_column(String(80), primary_key=True)
    display_name: Mapped[str] = mapped_column(String(160), nullable=False)
    aliases: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    panel: Mapped[str] = mapped_column(String(120), nullable=False)
    what_it_measures: Mapped[str] = mapped_column(Text, nullable=False)
    why_ordered: Mapped[str] = mapped_column(Text, nullable=False)
    review_status: Mapped[str] = mapped_column(
        String(40), nullable=False, default="pending_clinician_review"
    )
    reviewed_by: Mapped[str | None] = mapped_column(String(120), nullable=True)
    reviewed_at: Mapped[str | None] = mapped_column(String(40), nullable=True)


class EphemeralReportRow(Base):
    """Session-only parsed lab report with strict auto-expiry TTL."""

    __tablename__ = "ephemeral_reports"

    report_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    session_token_hash: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    storage_key: Mapped[str | None] = mapped_column(String(256), nullable=True)
    ocr_engine_used: Mapped[str] = mapped_column(String(64), nullable=False)
    is_demo: Mapped[bool] = mapped_column(default=False, nullable=False)
    biomarkers_json: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    explanation_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        index=True,
        nullable=False,
    )
