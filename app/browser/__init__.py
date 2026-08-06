"""Browser Engine package.

Provides a production-ready, asynchronous Playwright wrapper with
persistent profiles, cookie management, form filling, file upload/download,
screenshots, retry logic, and a mandatory human-review pause before
any job application submission.
"""

from app.browser.cookie_manager import load_cookies, save_cookies
from app.browser.engine import BrowserEngine
from app.browser.exceptions import (
    BrowserError,
    DownloadError,
    ElementNotFoundError,
    FormFillError,
    HumanReviewRequired,
    NavigationError,
    PauseWorkflow,
    UploadError,
)
from app.browser.human_review import pause_for_human_review
from app.browser.retry_manager import retry_async
from app.browser.session import BrowserSession

__all__ = [
    # Core
    "BrowserEngine",
    "BrowserSession",
    # Exceptions
    "BrowserError",
    "NavigationError",
    "ElementNotFoundError",
    "FormFillError",
    "DownloadError",
    "UploadError",
    "HumanReviewRequired",
    "PauseWorkflow",
    # Utilities
    "retry_async",
    "pause_for_human_review",
    "save_cookies",
    "load_cookies",
]
