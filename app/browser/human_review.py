"""Human-review pause mechanism.

Provides two strategies for pausing execution before a dangerous action
(e.g. clicking the Submit button):

1. **CLI mode**: blocks on ``input()`` in a thread executor.
2. **UI mode**: raises ``PauseWorkflow`` which the workflow executor or
   PySide6 UI catches and presents to the user.
"""

from __future__ import annotations

import asyncio

from loguru import logger

from app.browser.exceptions import PauseWorkflow

CLI_PROMPT = (
    "\n╔══════════════════════════════════════════════════╗\n"
    "║  HUMAN REVIEW REQUIRED                          ║\n"
    "║  Review the browser page, then press Enter      ║\n"
    "║  to continue — or type 'cancel' to abort.       ║\n"
    "╚══════════════════════════════════════════════════╝\n"
    "Your choice: "
)


async def pause_for_human_review(
    reason: str = "Final submission requires human confirmation",
    *,
    headless: bool = False,
) -> None:
    """Pause execution until the user confirms they are ready.

    In **headless** mode (or when a UI is driving the workflow) this
    function raises ``PauseWorkflow`` so the caller can persist state
    and wait for an external signal.  In interactive CLI mode it blocks
    on ``input()``.

    Args:
        reason: Human-readable reason for the pause.
        headless: If ``True``, raise ``PauseWorkflow`` immediately instead
            of waiting for console input.

    Raises:
        PauseWorkflow: Always raised in headless mode.
        KeyboardInterrupt: If the user presses Ctrl-C in CLI mode.
    """
    logger.warning(f"HUMAN REVIEW: {reason}")

    if headless:
        raise PauseWorkflow(reason)

    loop = asyncio.get_running_loop()
    response: str = await loop.run_in_executor(None, input, CLI_PROMPT)
    if response.strip().lower() == "cancel":
        raise PauseWorkflow("User chose to cancel during human review")
    logger.info("Human review complete — resuming workflow")
