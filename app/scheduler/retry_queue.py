"""Scheduler Retry Queue Module."""

import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from loguru import logger


@dataclass
class RetryItem:
    """Dataclass holding task retry context."""

    task_id: str
    job_url: str
    attempts: int = 0
    max_attempts: int = 3
    next_retry_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    payload: dict[str, Any] = field(default_factory=dict)


class RetryQueue:
    """Queue holding failed workflows for automated background retry."""

    def __init__(self) -> None:
        self._queue: list[RetryItem] = []

    def enqueue(self, item: RetryItem) -> None:
        item.attempts += 1
        self._queue.append(item)
        logger.info(f"Enqueued workflow '{item.task_id}' for retry (Attempt {item.attempts}/{item.max_attempts})")

    def pop_ready(self) -> list[RetryItem]:
        now = datetime.now(timezone.utc)
        ready = [item for item in self._queue if item.next_retry_at <= now and item.attempts <= item.max_attempts]
        self._queue = [item for item in self._queue if item not in ready and item.attempts <= item.max_attempts]
        return ready

    def count(self) -> int:
        return len(self._queue)
