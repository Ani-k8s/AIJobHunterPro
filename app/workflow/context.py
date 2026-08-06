"""Workflow Execution Context Module.

Carries state, job data, candidate profile, generated files, and execution metrics across steps.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
import uuid

from app.workflow.state import WorkflowState


@dataclass
class WorkflowContext:
    """Dataclass storing pipeline state and execution artifacts."""

    workflow_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    job_url: str = ""
    company_name: str = ""
    job_title: str = ""
    portal_name: str = "linkedin"

    master_resume_path: Path | None = None
    job_description: str = ""

    state: WorkflowState = WorkflowState.PENDING
    current_step: str = "INITIALIZING"

    # Execution Outputs
    ats_score: float = 0.0
    tailored_resume_path: Path | None = None
    cover_letter_path: Path | None = None
    screenshot_path: Path | None = None

    # Step Data Store
    data: dict[str, Any] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
