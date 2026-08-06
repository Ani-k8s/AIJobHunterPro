"""Workflow Execution Result Module."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.workflow.state import WorkflowState


@dataclass
class WorkflowResult:
    """Dataclass summarizing the final output of a workflow execution pass."""

    workflow_id: str
    state: WorkflowState
    job_title: str
    company_name: str
    ats_score: float = 0.0
    tailored_resume_path: Path | None = None
    cover_letter_path: Path | None = None
    screenshot_path: Path | None = None
    completed_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    error_message: str | None = None
    details: dict[str, Any] = field(default_factory=dict)
