"""Unit tests for Scheduler Engine, Duplicate Detector, and Retry Queue."""

import asyncio
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.scheduler.duplicate_detector import DuplicateDetector
from app.scheduler.engine import SchedulerEngine
from app.scheduler.retry_queue import RetryItem, RetryQueue


class TestScheduler(unittest.TestCase):
    """Test suite for Scheduler component."""

    def test_duplicate_detector(self):
        """Test URL hash deduplication."""
        detector = DuplicateDetector()
        url = "https://www.linkedin.com/jobs/view/1001"

        self.assertFalse(detector.is_duplicate(url))
        detector.mark_processed(url)
        self.assertTrue(detector.is_duplicate(url))

        # Test case insensitivity and whitespace handling
        self.assertTrue(detector.is_duplicate("  HTTPS://WWW.LINKEDIN.COM/jobs/view/1001 "))

    def test_retry_queue(self):
        """Test retry queue enqueuing and popping ready items."""
        queue = RetryQueue()
        item = RetryItem(task_id="t1", job_url="https://example.com/job")

        queue.enqueue(item)
        self.assertEqual(queue.count(), 1)

        ready = queue.pop_ready()
        self.assertEqual(len(ready), 1)
        self.assertEqual(queue.count(), 0)

    def test_scheduler_engine_start_stop(self):
        """Test starting and stopping background scheduler engine within async event loop."""

        async def run_test():
            scheduler = SchedulerEngine(interval_minutes=1)
            scheduler.start()
            self.assertTrue(scheduler.is_running)

            scheduler.stop()
            self.assertFalse(scheduler.is_running)

        asyncio.run(run_test())


if __name__ == "__main__":
    unittest.main()
