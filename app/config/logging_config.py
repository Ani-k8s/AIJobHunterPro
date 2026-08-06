"""Logging Configuration Module.

Configures enterprise logging using Loguru integrated with Rich console output
and rotating file logging. Intercepts standard Python library logs (logging module)
to ensure unified log handling.
"""

import logging
import sys
from typing import TYPE_CHECKING

from loguru import logger
from rich.console import Console
from rich.logging import RichHandler

if TYPE_CHECKING:
    from app.config.settings import Settings

# Global Rich Console Instance
console: Console = Console()


class InterceptHandler(logging.Handler):
    """Intercept standard library logging messages and redirect them to Loguru."""

    def emit(self, record: logging.LogRecord) -> None:
        # Get corresponding Loguru level if it exists
        try:
            level: str | int = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        # Find caller from where originated the logged message
        frame, depth = logging.currentframe(), 2
        while frame and frame.f_code.co_filename == logging.__file__:
            frame = frame.f_back  # type: ignore
            depth += 1

        logger.opt(depth=depth, exception=record.exc_info).log(
            level, record.getMessage()
        )


def configure_logging(settings: "Settings") -> None:
    """Configure Loguru sinks for Rich console output and rotating file storage.

    Args:
        settings: Initialized application settings instance.
    """
    # Clear default Loguru handlers
    logger.remove()

    # 1. Rich Console Sink Configuration
    rich_handler = RichHandler(
        console=console,
        rich_tracebacks=True,
        tracebacks_show_locals=settings.debug,
        show_path=settings.debug,
    )

    logger.add(
        rich_handler,
        level=settings.log_level,
        format="{message}",
        backtrace=settings.debug,
        diagnose=settings.debug,
    )

    # 2. Rotating File Sink Configuration
    log_file_path = settings.logs_dir / "app.log"
    file_format = (
        "{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | "
        "{name}:{function}:{line} - {message}"
    )

    logger.add(
        sink=str(log_file_path),
        level=settings.log_level,
        format=file_format,
        rotation="10 MB",
        retention="30 days",
        compression="zip",
        enqueue=True,
        encoding="utf-8",
    )

    # 3. Intercept standard logging (SQLAlchemy, asyncio, uvicorn, etc.)
    logging.basicConfig(handlers=[InterceptHandler()], level=0, force=True)

    # Silence noisy third-party loggers if needed
    for logger_name in ("urllib3", "asyncio", "pydantic"):
        logging.getLogger(logger_name).handlers = [InterceptHandler()]

    logger.info(
        f"Logging system initialized. Environment: [bold cyan]{settings.app_env}[/bold cyan] | "
        f"Level: [bold green]{settings.log_level}[/bold green]",
        extra={"markup": True},
    )
