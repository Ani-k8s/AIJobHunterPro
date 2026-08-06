"""Unit and integration tests for Browser Engine component."""

import asyncio
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.browser.cookie_manager import load_cookies, save_cookies
from app.browser.exceptions import (
    BrowserError,
    ElementNotFoundError,
    HumanReviewRequired,
    PauseWorkflow,
)
from app.browser.retry_manager import retry_async


class TestBrowserEngine(unittest.TestCase):
    """Test suite for Browser Engine components."""

    def test_browser_exceptions_hierarchy(self):
        """Verify that browser exceptions inherit from BrowserError and AIJobHunterError."""
        err = ElementNotFoundError(selector="#submit-button")
        self.assertIsInstance(err, BrowserError)
        self.assertEqual(err.selector, "#submit-button")
        self.assertIn("Element not found", str(err))

        pause_err = PauseWorkflow("Manual review needed")
        self.assertIsInstance(pause_err, HumanReviewRequired)
        self.assertIsInstance(pause_err, BrowserError)

    def test_cookie_manager_save_load(self):
        """Test cookie serialization and deserialization."""
        tmp_dir = Path("data/cache/test_tmp")
        tmp_dir.mkdir(parents=True, exist_ok=True)
        cookie_file = tmp_dir / "test_cookies.json"
        sample_cookies = [
            {"name": "session_id", "value": "xyz123", "domain": ".example.com", "path": "/"}
        ]

        save_cookies(sample_cookies, path=cookie_file)
        self.assertTrue(cookie_file.exists())

        loaded = load_cookies(path=cookie_file)
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0]["name"], "session_id")
        self.assertEqual(loaded[0]["value"], "xyz123")

        if cookie_file.exists():
            cookie_file.unlink()

    def test_retry_async_decorator(self):
        """Test retry_async decorator with exponential backoff on transient errors."""
        attempts = 0

        @retry_async(max_retries=2, base_delay=0.01, jitter=False)
        async def flaky_func():
            nonlocal attempts
            attempts += 1
            if attempts < 3:
                raise ValueError("Transient error")
            return "success"

        res = asyncio.run(flaky_func())
        self.assertEqual(res, "success")
        self.assertEqual(attempts, 3)


if __name__ == "__main__":
    unittest.main()
