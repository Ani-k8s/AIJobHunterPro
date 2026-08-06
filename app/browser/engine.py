"""Playwright browser engine with persistent context.

``BrowserEngine`` manages the Playwright lifecycle and provides a
persistent ``BrowserContext`` that stores cookies, local storage, and
session data under ``DATA_BROWSER_DIR``.

Usage::

    async with BrowserEngine() as engine:
        session = await engine.new_session()
        await session.goto("https://example.com")
        await session.screenshot("example")
        await session.close()
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING

from loguru import logger
from playwright.async_api import (
    Browser,
    BrowserContext,
    Playwright,
    async_playwright,
)

from app.browser.cookie_manager import load_cookies, save_cookies
from app.browser.exceptions import BrowserError
from app.config.constants import DATA_BROWSER_DIR
from app.config.settings import get_settings

if TYPE_CHECKING:
    from app.browser.session import BrowserSession

STORAGE_STATE_PATH: Path = DATA_BROWSER_DIR / "storage_state.json"


class BrowserEngine:
    """Manages Playwright browser lifecycle and a persistent context.

    The context stores cookies, local-storage and session-storage under
    ``DATA_BROWSER_DIR``.  Calling ``close()`` persists the state so the
    next launch picks up where it left off.
    """

    def __init__(self) -> None:
        self._playwright: Playwright | None = None
        self._browser: Browser | None = None
        self._context: BrowserContext | None = None
        self._is_initialized: bool = False

    @property
    def is_initialized(self) -> bool:
        """Return ``True`` if the engine has been started."""
        return self._is_initialized

    async def start(self) -> None:
        """Launch Playwright Chromium and create/restore a persistent context.

        Raises:
            BrowserError: If Playwright fails to launch.
        """
        if self._is_initialized:
            logger.debug("BrowserEngine already running — reusing context")
            return

        settings = get_settings()
        headless = settings.browser_headless
        timeout = settings.browser_timeout

        try:
            logger.info(
                f"Launching Playwright Chromium (headless={headless}, timeout={timeout}ms)"
            )
            self._playwright = await async_playwright().start()
            self._browser = await self._playwright.chromium.launch(headless=headless)

            # Restore previous storage state if available
            storage_state = str(STORAGE_STATE_PATH) if STORAGE_STATE_PATH.exists() else None

            self._context = await self._browser.new_context(
                viewport={"width": 1280, "height": 900},
                accept_downloads=True,
                storage_state=storage_state,
            )
            self._context.set_default_timeout(timeout)

            # Restore cookies saved from previous runs
            saved_cookies = load_cookies()
            if saved_cookies:
                await self._context.add_cookies(saved_cookies)

            self._is_initialized = True
            logger.success("BrowserEngine started with persistent context")

        except Exception as exc:
            raise BrowserError(
                f"Failed to launch Playwright: {exc}",
                details={"error": str(exc)},
            ) from exc

    async def new_session(self) -> "BrowserSession":
        """Open a new page wrapped in a :class:`BrowserSession`.

        Returns:
            BrowserSession: High-level wrapper around the Playwright Page.

        Raises:
            BrowserError: If the engine has not been started.
        """
        if not self._is_initialized or self._context is None:
            raise BrowserError("BrowserEngine not started — call start() first")

        from app.browser.session import BrowserSession  # deferred to avoid circular

        page = await self._context.new_page()
        return BrowserSession(page)

    async def close(self) -> None:
        """Persist state and shut down the browser engine gracefully."""
        if self._context is not None:
            try:
                # Save storage state (localStorage, sessionStorage)
                DATA_BROWSER_DIR.mkdir(parents=True, exist_ok=True)
                await self._context.storage_state(path=str(STORAGE_STATE_PATH))

                # Save cookies
                cookies = await self._context.cookies()
                save_cookies(cookies)
            except Exception as exc:
                logger.warning(f"Failed to persist browser state: {exc}")

            await self._context.close()
            self._context = None

        if self._browser is not None:
            await self._browser.close()
            self._browser = None

        if self._playwright is not None:
            await self._playwright.stop()
            self._playwright = None

        self._is_initialized = False
        logger.success("BrowserEngine shut down and state persisted")

    # ------------------------------------------------------------------
    # Async context-manager support
    # ------------------------------------------------------------------
    async def __aenter__(self) -> "BrowserEngine":
        await self.start()
        return self

    async def __aexit__(self, exc_type: type | None, exc: BaseException | None, tb: object) -> None:
        await self.close()
