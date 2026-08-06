"""Job Application Database Model Module."""

from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, Float, Index, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, utc_now


class JobApplicationRecord(Base):
    """SQLAlchemy ORM model for tracking submitted or in-progress job applications."""

    __tablename__ = "job_applications"

    job_title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    company_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    job_url: Mapped[str] = mapped_column(Text, nullable=False)
    portal_name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)

    status: Mapped[str] = mapped_column(
        String(50), default="PENDING_REVIEW", nullable=False, index=True
    )  # PENDING_REVIEW, SUBMITTED, REJECTED, INTERVIEWING, OFFER
    ats_score: Mapped[float | None] = mapped_column(Float, nullable=True)

    master_resume_path: Mapped[str] = mapped_column(Text, nullable=False)
    tailored_resume_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    cover_letter_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    screenshot_path: Mapped[str | None] = mapped_column(Text, nullable=True)

    submitted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    extra_metadata: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)

    __table_args__ = (
        Index("idx_job_app_company_title", "company_name", "job_title"),
    )
