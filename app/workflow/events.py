"""Workflow Event Bus Module.

Provides event publishing and subscription mechanisms for UI updates and logging.
"""

from typing import Any, Callable

from loguru import logger


class WorkflowEventBus:
    """Pub/Sub event dispatcher for workflow execution events."""

    _subscribers: dict[str, list[Callable[[str, dict[str, Any]], None]]] = {}

    @classmethod
    def subscribe(cls, event_type: str, callback: Callable[[str, dict[str, Any]], None]) -> None:
        if event_type not in cls._subscribers:
            cls._subscribers[event_type] = []
        cls._subscribers[event_type].append(callback)

    @classmethod
    def publish(cls, event_type: str, payload: dict[str, Any]) -> None:
        logger.debug(f"Workflow Event Published: [{event_type}] {payload}")
        if event_type in cls._subscribers:
            for cb in cls._subscribers[event_type]:
                try:
                    cb(event_type, payload)
                except Exception as err:
                    logger.warning(f"Error in workflow event subscriber callback: {err}")
