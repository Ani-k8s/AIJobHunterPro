"""Workflow Execution Logger Module."""

from typing import Any

from loguru import logger


class WorkflowLogger:
    """Specialized logger wrapper for workflow step execution logging."""

    def __init__(self, workflow_id: str) -> None:
        self.workflow_id = workflow_id

    def log_step(self, step_name: str, message: str, status: str = "INFO", details: dict[str, Any] | None = None) -> None:
        formatted = f"[Workflow {self.workflow_id[:8]}] Step '{step_name}': {message}"
        if status == "SUCCESS":
            logger.success(formatted)
        elif status == "WARNING":
            logger.warning(formatted)
        elif status == "ERROR":
            logger.error(formatted)
        else:
            logger.info(formatted)
