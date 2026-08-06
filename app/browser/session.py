"""High-level browser session wrapper.

``BrowserSession`` wraps a single Playwright ``Page`` and exposes
navigation, click, fill, form-fill, download, upload, screenshot,
and human-review helpers — all with built-in retry via ``@retry_async``.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from loguru import logger
from playwright.async_api import Page, TimeoutError as PlaywrightTimeout

from app.browser.downloads import handle_download
from app.browser.exceptions import (
    ElementNotFoundError,
    NavigationError,
    PauseWorkflow,
)
from app.browser.form_filler import fill_form
from app.browser.human_review import pause_for_human_review
from app.browser.retry_manager import retry_async
from app.browser.screenshots import take_screenshot
from app.browser.uploads import upload_file


class BrowserSession:
    """Thin async wrapper around a Playwright ``Page``.

    Every interaction method is decorated with ``@retry_async`` so transient
    failures (network blips, slow-loading elements) are handled automatically.
    """

    def __init__(self, page: Page) -> None:
        """Initialize with an open Playwright page.

        Args:
            page: An active Playwright Page instance.
        """
        self.page = page

    # ------------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------------
    @retry_async(max_retries=2)
    async def goto(self, url: str, wait_until: str = "load") -> None:
        """Navigate to ``url``.

        Args:
            url: Target URL.
            wait_until: Playwright load state (``load``, ``domcontentloaded``,
                ``networkidle``).

        Raises:
            NavigationError: On timeout or network failure.
        """
        logger.info(f"Navigating → {url}")
        try:
            await self.page.goto(url, wait_until=wait_until)
        except PlaywrightTimeout as exc:
            raise NavigationError(
                f"Navigation timed out: {url}",
                details={"url": url, "error": str(exc)},
            ) from exc

    @retry_async(max_retries=1)
    async def wait_for(self, selector: str, timeout: int = 10_000) -> None:
        """Wait for an element to appear on the page.

        Args:
            selector: CSS or XPath selector.
            timeout: Milliseconds to wait.

        Raises:
            ElementNotFoundError: If the element does not appear in time.
        """
        try:
            await self.page.wait_for_selector(selector, timeout=timeout)
        except PlaywrightTimeout as exc:
            raise ElementNotFoundError(selector, {"error": str(exc)}) from exc

    # ------------------------------------------------------------------
    # Element interactions
    # ------------------------------------------------------------------
    @retry_async()
    async def click(self, selector: str, timeout: int = 10_000) -> None:
        """Click an element.

        Args:
            selector: CSS or XPath selector.
            timeout: Milliseconds to wait for the element.

        Raises:
            ElementNotFoundError: If the element is not found.
        """
        logger.debug(f"Click → {selector}")
        try:
            await self.page.click(selector, timeout=timeout)
        except PlaywrightTimeout as exc:
            raise ElementNotFoundError(selector, {"error": str(exc)}) from exc

    @retry_async()
    async def fill(self, selector: str, value: str, timeout: int = 10_000) -> None:
        """Fill a text input.

        Args:
            selector: CSS or XPath selector.
            value: Text value to insert.
            timeout: Milliseconds to wait.
        """
        logger.debug(f"Fill {selector} ← {value[:40]}")
        try:
            await self.page.fill(selector, value, timeout=timeout)
        except PlaywrightTimeout as exc:
            raise ElementNotFoundError(selector, {"error": str(exc)}) from exc

    @retry_async()
    async def select(self, selector: str, value: str, timeout: int = 10_000) -> None:
        """Select an option from a ``<select>`` element.

        Args:
            selector: CSS selector for the ``<select>``.
            value: ``value`` attribute of the ``<option>`` to select.
            timeout: Milliseconds to wait.
        """
        logger.debug(f"Select {selector} ← {value}")
        try:
            await self.page.select_option(selector, value=value, timeout=timeout)
        except PlaywrightTimeout as exc:
            raise ElementNotFoundError(selector, {"error": str(exc)}) from exc

    # ------------------------------------------------------------------
    # Composite helpers (delegate to dedicated modules)
    # ------------------------------------------------------------------
    async def fill_form(self, fields: Mapping[str, Any]) -> int:
        """Fill multiple form fields. See :func:`form_filler.fill_form`."""
        return await fill_form(self.page, fields)

    async def upload(self, selector: str, file_path: str | Path) -> None:
        """Upload a file. See :func:`uploads.upload_file`."""
        await upload_file(self.page, selector, file_path)

    async def screenshot(self, name: str) -> Path:
        """Capture a screenshot. See :func:`screenshots.take_screenshot`."""
        return await take_screenshot(self.page, name)

    async def download(self, click_selector: str, timeout: int = 30_000) -> Path:
        """Click a link that triggers a download and return the file path.

        Args:
            click_selector: CSS selector for the element that starts the download.
            timeout: Milliseconds to wait for the download event.

        Returns:
            Path: Path to the downloaded file.
        """
        async with self.page.expect_download(timeout=timeout) as dl_info:
            await self.click(click_selector)
        dl = await dl_info.value
        return await handle_download(dl)

    # ------------------------------------------------------------------
    # Page introspection
    # ------------------------------------------------------------------
    async def get_text(self, selector: str) -> str:
        """Return the ``innerText`` of an element."""
        return (await self.page.inner_text(selector)).strip()

    async def get_html(self) -> str:
        """Return the full page HTML."""
        return await self.page.content()

    async def get_url(self) -> str:
        """Return the current page URL."""
        return self.page.url

    async def get_title(self) -> str:
        """Return the page title."""
        return await self.page.title()

    # ------------------------------------------------------------------
    # Cookie access (context-level)
    # ------------------------------------------------------------------
    async def get_cookies(self) -> list[dict[str, Any]]:
        """Return all cookies for the current context."""
        return await self.page.context.cookies()

    async def add_cookies(self, cookies: list[dict[str, Any]]) -> None:
        """Add cookies to the current context."""
        await self.page.context.add_cookies(cookies)

    # ------------------------------------------------------------------
    # Human review (SAFETY)
    # ------------------------------------------------------------------
    async def pause_for_review(
        self,
        reason: str = "Final submission requires human confirmation",
    ) -> None:
        """Pause execution for human review.

        In headed mode the user interacts in the console; in headless mode
        ``PauseWorkflow`` is raised so the workflow executor can persist state.

        Args:
            reason: Why the pause is needed.

        Raises:
            PauseWorkflow: In headless mode.
        """
        headless = self.page.context.browser is not None and (
            self.page.context.browser.browser_type.name == "chromium"
        )
        # Determine headless from settings rather than browser introspection
        from app.config.settings import get_settings

        await pause_for_human_review(
            reason, headless=get_settings().browser_headless
        )

    # ------------------------------------------------------------------
    # Cleanup
    # ------------------------------------------------------------------
    async def close(self) -> None:
        """Close the underlying Playwright page."""
        if not self.page.is_closed():
            await self.page.close()
        logger.debug("BrowserSession page closed")
