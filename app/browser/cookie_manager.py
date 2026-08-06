"""Cookie persistence manager.

Saves and restores browser cookies to/from a JSON file under
``DATA_BROWSER_DIR`` so sessions survive application restarts.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from loguru import logger

from app.config.constants import DATA_BROWSER_DIR

COOKIE_FILE: Path = DATA_BROWSER_DIR / "cookies.json"


def save_cookies(cookies: list[dict[str, Any]], path: Path = COOKIE_FILE) -> None:
    """Persist cookies list to a JSON file.

    Args:
        cookies: List of cookie dictionaries (as returned by Playwright).
        path: Target file path.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(cookies, indent=2, default=str), encoding="utf-8")
    logger.debug(f"Saved {len(cookies)} cookies to {path}")


def load_cookies(path: Path = COOKIE_FILE) -> list[dict[str, Any]]:
    """Load cookies from a JSON file.

    Args:
        path: Source file path.

    Returns:
        list[dict[str, Any]]: List of cookie dictionaries, or empty list
        if the file does not exist.
    """
    if not path.exists():
        logger.debug(f"No cookie file found at {path}")
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        logger.debug(f"Loaded {len(data)} cookies from {path}")
        return data  # type: ignore[no-any-return]
    except (json.JSONDecodeError, OSError) as exc:
        logger.warning(f"Failed to load cookies from {path}: {exc}")
        return []
