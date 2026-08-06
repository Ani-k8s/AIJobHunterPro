"""Scheduled Task Database Model Module."""

from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, utc_now


class ScheduledTaskRecord(Base):
    """SQLAlchemy ORM model for storing scheduled recurring search tasks."""

    __tablename__ = "scheduled_tasks"

    task_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    role_keyword: Mapped[str] = mapped_column(String(255), nullable=False)
    location: Mapped[str] = mapped_column(String(255), default="")
    portal_name: Mapped[str] = mapped_column(String(100), default="linkedin")

    interval_minutes: Mapped[int] = mapped_column(Integer, default=60)
    is_active: Mapped[bool] = mapped_column(default=True, index=True)

    last_run_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    next_run_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    run_count: Mapped[int] = mapped_column(Integer, default=0)
    master_resume_path: Mapped[str] = mapped_column(Text, nullable=False)
    extra_config: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
