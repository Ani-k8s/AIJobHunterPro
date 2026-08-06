"""Workflow State Classification Enum Module."""

from enum import Enum


class WorkflowState(str, Enum):
    """Execution state classification of application workflows."""

    PENDING = "PENDING"
    RUNNING = "RUNNING"
    PAUSED_FOR_REVIEW = "PAUSED_FOR_REVIEW"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"
