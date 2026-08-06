"""File upload helper.

Provides a single async function to set file inputs on a Playwright page.
"""

from __future__ import annotations

from pathlib import Path

from loguru import logger
from playwright.async_api import Page

from app.browser.exceptions import UploadError


async def upload_file(page: Page, selector: str, file_path: str | Path) -> None:
    """Upload a file by setting the value of a file-input element.

    Args:
        page: Active Playwright page.
        selector: CSS selector for the ``<input type="file">`` element.
        file_path: Absolute or relative path to the file to upload.

    Raises:
        UploadError: If the selector is not found or the upload fails.
    """
    resolved = Path(file_path).resolve()
    if not resolved.exists():
        raise UploadError(
            f"Upload file does not exist: {resolved}",
            details={"selector": selector, "path": str(resolved)},
        )
    try:
        await page.set_input_files(selector, str(resolved))
        logger.info(f"Uploaded {resolved.name} via selector '{selector}'")
    except Exception as exc:
        raise UploadError(
            f"File upload failed for selector '{selector}': {exc}",
            details={"selector": selector, "path": str(resolved), "error": str(exc)},
        ) from exc
