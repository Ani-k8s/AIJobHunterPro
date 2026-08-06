"""Resume History ORM Model Module.

Provides SQLAlchemy 2.0 ORM models for persisting generated tailored resumes,
ATS scores, version history, and cover letters in SQLite database.
"""

from typing import Any

from sqlalchemy import Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class GeneratedResumeRecord(Base):
    """SQLAlchemy model for storing tailored resume generations and version tracking."""

    __tablename__ = "generated_resumes"

    # Input Metadata
    master_resume_path: Mapped[str] = mapped_column(String(500), nullable=False)
    job_title: Mapped[str] = mapped_column(String(200), nullable=True, default="")
    company_name: Mapped[str] = mapped_column(String(200), nullable=True, default="")
    job_description_raw: Mapped[str] = mapped_column(Text, nullable=False)

    # ATS Scoring & Intelligence Output
    ats_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    missing_keywords_json: Mapped[str] = mapped_column(Text, nullable=True, default="[]")
    skill_gap_json: Mapped[str] = mapped_column(Text, nullable=True, default="{}")

    # Tailored Document Payloads
    tailored_summary: Mapped[str] = mapped_column(Text, nullable=True, default="")
    tailored_resume_json: Mapped[str] = mapped_column(Text, nullable=False)

    # Output File Paths
    tailored_docx_path: Mapped[str] = mapped_column(String(500), nullable=True, default="")
    tailored_pdf_path: Mapped[str] = mapped_column(String(500), nullable=True, default="")
    cover_letter_path: Mapped[str] = mapped_column(String(500), nullable=True, default="")
    cover_letter_text: Mapped[str] = mapped_column(Text, nullable=True, default="")

    # Version Tracking
    version: Mapped[str] = mapped_column(String(50), nullable=False, default="v1.0")

    def to_summary_dict(self) -> dict[str, Any]:
        """Return serialized dictionary of record summary."""
        return {
            "id": self.id,
            "job_title": self.job_title,
            "company_name": self.company_name,
            "ats_score": self.ats_score,
            "version": self.version,
            "tailored_docx_path": self.tailored_docx_path,
            "tailored_pdf_path": self.tailored_pdf_path,
            "cover_letter_path": self.cover_letter_path,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
