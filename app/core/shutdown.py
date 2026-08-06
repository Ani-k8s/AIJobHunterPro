"""Application Shutdown Lifecycle Module.

Encapsulates application teardown logic: disposing database connection pools,
flushing log streams, and releasing system resources safely.
"""

from typing import Any

from loguru import logger

from app.config.settings import Settings, get_settings
from app.core.exceptions import LifecycleError
from app.database.database import get_db_manager


class ApplicationShutdown:
    """Orchestrates graceful application teardown."""

    def __init__(self, settings: Settings | None = None) -> None:
        """Initialize shutdown runner.

        Args:
            settings: Optional explicit settings instance.
        """
        self.settings = settings or get_settings()

    async def execute(self) -> dict[str, Any]:
        """Execute full application shutdown sequence.

        Returns:
            dict[str, Any]: Summary dictionary of shutdown execution status.

        Raises:
            LifecycleError: If shutdown teardown encounters errors.
        """
        shutdown_summary: dict[str, Any] = {
            "status": "FAILED",
            "database_closed": False,
        }

        try:
            logger.info("Initiating application shutdown sequence...")

            # 1. Dispose Database Connection Engine
            db_manager = get_db_manager(self.settings)
            await db_manager.close()
            shutdown_summary["database_closed"] = True

            shutdown_summary["status"] = "SUCCESS"
            logger.success("Application shutdown sequence completed gracefully.")
            return shutdown_summary

        except Exception as err:
            logger.error(f"Error encountered during application shutdown: {err}")
            raise LifecycleError(
                "Application shutdown sequence encountered errors.",
                details={"error": str(err)},
            ) from err


async def run_shutdown() -> dict[str, Any]:
    """Helper entry point function for executing application shutdown."""
    runner = ApplicationShutdown()
    return await runner.execute()
