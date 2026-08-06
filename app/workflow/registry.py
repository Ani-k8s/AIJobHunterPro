"""Workflow Step Registry Module."""

from typing import Any, Callable, Coroutine

from app.workflow.context import WorkflowContext

StepHandler = Callable[[WorkflowContext], Coroutine[Any, Any, None]]


class WorkflowRegistry:
    """Registry storing executable step sequences for workflows."""

    _steps: list[tuple[str, StepHandler]] = []

    @classmethod
    def register_step(cls, step_name: str, handler: StepHandler) -> None:
        cls._steps.append((step_name, handler))

    @classmethod
    def get_steps(cls) -> list[tuple[str, StepHandler]]:
        return list(cls._steps)

    @classmethod
    def clear(cls) -> None:
        cls._steps.clear()
