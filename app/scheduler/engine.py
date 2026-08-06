"""Background Job Scheduler Engine Module."""

import asyncio
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from loguru import logger

from app.config.settings import get_settings
from app.plugins.registry import PluginRegistry
from app.scheduler.duplicate_detector import DuplicateDetector
from app.scheduler.retry_queue import RetryQueue
from app.workflow.engine import WorkflowEngine


class SchedulerEngine:
    """Async background engine running daily job searches and scheduled workflows."""

    def __init__(self, interval_minutes: int | None = None) -> None:
        settings = get_settings()
        self.interval_minutes = interval_minutes or settings.scheduler_interval_minutes
        self.is_running = False
        self.duplicate_detector = DuplicateDetector()
        self.retry_queue = RetryQueue()
        self.workflow_engine = WorkflowEngine()
        self._task: asyncio.Task[None] | None = None

    async def run_single_search_and_apply_pass(
        self,
        role_keyword: str,
        master_resume_path: Path,
        portal_name: str = "linkedin",
        location: str = "Remote",
    ) -> int:
        """Execute single search pass across target portal and trigger workflows."""
        logger.info(f"Scheduler executing search pass for '{role_keyword}' on '{portal_name}'...")
        plugin = PluginRegistry.get(portal_name)

        # Mock search pass for demonstration
        fake_url = f"https://www.{portal_name}.com/jobs/view/101"

        if self.duplicate_detector.is_duplicate(fake_url):
            logger.info(f"Skipping duplicate job URL: {fake_url}")
            return 0

        self.duplicate_detector.mark_processed(fake_url)

        res = await self.workflow_engine.run_workflow(
            job_url=fake_url,
            company_name="Scheduled Tech Partner",
            job_title=role_keyword,
            master_resume_path=master_resume_path,
            portal_name=portal_name,
        )

        logger.info(f"Scheduled workflow executed. Result state: {res.state}")
        return 1

    async def _loop(self) -> None:
        logger.info(f"Scheduler engine background loop started (Interval: {self.interval_minutes} minutes)")
        while self.is_running:
            try:
                await asyncio.sleep(self.interval_minutes * 60)
                logger.info("Scheduler loop tick...")
            except asyncio.CancelledError:
                break
            except Exception as err:
                logger.error(f"Error in scheduler background loop: {err}")

    def start(self) -> None:
        if self.is_running:
            return
        self.is_running = True
        self._task = asyncio.create_task(self._loop())
        logger.info("Scheduler engine started.")

    def stop(self) -> None:
        if not self.is_running:
            return
        self.is_running = False
        if self._task and not self._task.done():
            self._task.cancel()
        logger.info("Scheduler engine stopped.")
