"""Screenshot capture utility.

Captures full-page screenshots with timestamped filenames and stores
them under ``DATA_SCREENSHOTS_DIR``.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from loguru import logger
from playwright.async_api import Page

from app.config.constants import DATA_SCREENSHOTS_DIR


async def take_screenshot(page: Page, name: str) -> Path:
    """Capture a full-page screenshot.

    Args:
        page: Active Playwright page.
        name: Descriptive label used in the filename (sanitised).

    Returns:
        Path: Absolute path to the saved PNG file.
    """
    clean_name = "".join(c if c.isalnum() or c in ("_", "-") else "_" for c in name)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filename = f"{ts}_{clean_name}.png"
    DATA_SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = DATA_SCREENSHOTS_DIR / filename
    await page.screenshot(path=str(out_path), full_page=True)
    logger.info(f"Screenshot saved → {out_path}")
    return out_path
