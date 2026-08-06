"""Download handler utilities.

Moves completed Playwright downloads to ``DATA_DOWNLOADS_DIR`` and
returns the final path so callers never need to deal with Playwright's
temporary download location.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from loguru import logger
from playwright.async_api import Download

from app.browser.exceptions import DownloadError
from app.config.constants import DATA_DOWNLOADS_DIR


async def handle_download(download: Download) -> Path:
    """Wait for a Playwright download to complete and move it to the data dir.

    Args:
        download: An in-flight Playwright ``Download`` object.

    Returns:
        Path: Final file path inside ``DATA_DOWNLOADS_DIR``.

    Raises:
        DownloadError: If the download fails or the file cannot be moved.
    """
    try:
        tmp_path = await download.path()
        if tmp_path is None:
            failure = await download.failure()
            raise DownloadError(
                f"Download failed: {failure}",
                details={"suggested_filename": download.suggested_filename},
            )
        target = DATA_DOWNLOADS_DIR / download.suggested_filename
        DATA_DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
        shutil.move(str(tmp_path), str(target))
        logger.info(f"Download saved → {target}")
        return target
    except DownloadError:
        raise
    except Exception as exc:
        raise DownloadError(
            f"Unexpected download handling error: {exc}",
            details={"error": str(exc)},
        ) from exc
