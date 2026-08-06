"""Application Startup Lifecycle Module.

Encapsulates application boot logic: configuration verification, directory creation,
structured logging setup, and database connectivity checks.
"""

from typing import Any

from loguru import logger

from app.config.logging_config import configure_logging
from app.config.settings import Settings, get_settings
from app.core.exceptions import LifecycleError
from app.database.database import get_db_manager


class ApplicationStartup:
    """Orchestrates application startup tasks."""

    def __init__(self, settings: Settings | None = None) -> None:
        """Initialize startup runner.

        Args:
            settings: Optional explicit settings instance.
        """
        self.settings = settings or get_settings()

    async def execute(self) -> dict[str, Any]:
        """Execute full application startup sequence.

        Returns:
            dict[str, Any]: Summary dictionary of startup status and health metrics.

        Raises:
            LifecycleError: If any critical startup task fails.
        """
        startup_summary: dict[str, Any] = {
            "status": "FAILED",
            "app_name": self.settings.app_name,
            "environment": self.settings.app_env,
            "database_healthy": False,
        }

        try:
            # 1. Ensure required data/log directories exist
            self.settings.ensure_directories_exist()

            # 2. Configure Loguru + Rich logging sinks
            configure_logging(self.settings)
            logger.info("Initializing AI Job Hunter Pro foundation...")

            # 3. Initialize Database Manager & Verify Health
            db_manager = get_db_manager(self.settings)
            db_manager.init_async_engine()

            # 4. Initialize Database Schema
            await db_manager.init_schema()

            # 5. Perform Connection Health Check
            is_healthy = await db_manager.check_health()
            startup_summary["database_healthy"] = is_healthy

            if not is_healthy:
                logger.warning("Database connected but health check query failed.")
            else:
                logger.success("Database connection health verified successfully.")

            startup_summary["status"] = "SUCCESS"
            logger.info("Application startup lifecycle completed successfully.")
            return startup_summary

        except Exception as err:
            logger.critical(f"Critical failure during application startup: {err}")
            raise LifecycleError(
                "Application startup sequence failed.",
                details={"error": str(err)},
            ) from err


async def run_startup() -> dict[str, Any]:
    """Helper entry point function for executing application startup."""
    runner = ApplicationStartup()
    return await runner.execute()
