"""Workflow Step Executor Module."""

from typing import Any

from loguru import logger

from app.browser.exceptions import PauseWorkflow
from app.workflow.context import WorkflowContext
from app.workflow.events import WorkflowEventBus
from app.workflow.logger import WorkflowLogger
from app.workflow.registry import WorkflowRegistry
from app.workflow.state import WorkflowState


class WorkflowExecutor:
    """Executes registered workflow step pipeline."""

    def __init__(self, context: WorkflowContext) -> None:
        self.context = context
        self.wf_logger = WorkflowLogger(context.workflow_id)

    async def execute_all(self) -> WorkflowContext:
        self.context.state = WorkflowState.RUNNING
        WorkflowEventBus.publish("WORKFLOW_STARTED", {"workflow_id": self.context.workflow_id})

        steps = WorkflowRegistry.get_steps()
        for step_name, handler in steps:
            self.context.current_step = step_name
            self.wf_logger.log_step(step_name, "Starting step execution...")
            WorkflowEventBus.publish("STEP_STARTED", {"workflow_id": self.context.workflow_id, "step": step_name})

            try:
                await handler(self.context)
                self.wf_logger.log_step(step_name, "Step completed successfully.", status="SUCCESS")
                WorkflowEventBus.publish("STEP_COMPLETED", {"workflow_id": self.context.workflow_id, "step": step_name})
            except PauseWorkflow as pause_err:
                self.context.state = WorkflowState.PAUSED_FOR_REVIEW
                self.wf_logger.log_step(step_name, f"Workflow paused for human review: {pause_err}", status="WARNING")
                WorkflowEventBus.publish("WORKFLOW_PAUSED", {"workflow_id": self.context.workflow_id, "reason": str(pause_err)})
                return self.context
            except Exception as err:
                self.context.state = WorkflowState.FAILED
                self.context.errors.append(str(err))
                self.wf_logger.log_step(step_name, f"Step failed: {err}", status="ERROR")
                WorkflowEventBus.publish("WORKFLOW_FAILED", {"workflow_id": self.context.workflow_id, "error": str(err)})
                return self.context

        self.context.state = WorkflowState.COMPLETED
        WorkflowEventBus.publish("WORKFLOW_COMPLETED", {"workflow_id": self.context.workflow_id})
        return self.context
