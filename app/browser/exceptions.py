"""Browser engine exception hierarchy.

All browser-related errors inherit from ``BrowserError`` which itself
inherits from the project-wide ``AIJobHunterError`` so that top-level
handlers can catch everything uniformly.
"""

from __future__ import annotations

from typing import Any

from app.core.exceptions import AIJobHunterError


class BrowserError(AIJobHunterError):
    """Base exception for all browser-engine operations."""

    def __init__(
        self,
        message: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, code="BROWSER_ERROR", details=details)


class NavigationError(BrowserError):
    """Raised when page navigation fails or times out."""


class ElementNotFoundError(BrowserError):
    """Raised when a CSS/XPath selector cannot be located on the page."""

    def __init__(self, selector: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(
            f"Element not found: {selector}",
            details={**(details or {}), "selector": selector},
        )
        self.selector = selector


class FormFillError(BrowserError):
    """Raised when a form field cannot be filled."""


class DownloadError(BrowserError):
    """Raised when a file download fails or times out."""


class UploadError(BrowserError):
    """Raised when a file upload fails."""


class HumanReviewRequired(BrowserError):
    """Raised when the workflow must pause for human confirmation.

    The workflow executor should catch this, persist state, and wait
    for an explicit user signal before continuing.
    """

    def __init__(self, reason: str = "User review required before submission") -> None:
        super().__init__(reason, details={"pause_reason": reason})
        self.reason = reason


class PauseWorkflow(HumanReviewRequired):
    """Semantic alias used by the workflow executor step definitions."""
