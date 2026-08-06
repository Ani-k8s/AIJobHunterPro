"""Workflow History Database Model Module."""

from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, Float, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, utc_now


class WorkflowHistoryRecord(Base):
    """SQLAlchemy ORM model for storing workflow execution history."""

    __tablename__ = "workflow_history"

    workflow_id: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    job_title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    company_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    job_url: Mapped[str] = mapped_column(Text, nullable=False)
    portal_name: Mapped[str] = mapped_column(String(100), nullable=False)

    state: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    ats_score: Mapped[float] = mapped_column(Float, default=0.0)

    tailored_resume_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    cover_letter_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    screenshot_path: Mapped[str | None] = mapped_column(Text, nullable=True)

    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    execution_data: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
