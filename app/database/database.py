"""Database Engine Management Module.

Manages async and sync SQLAlchemy 2.0 database engines for SQLite/DuckDB.
Provides connection pooling, health checks, schema initialization, and disposal.
"""

from typing import TYPE_CHECKING

from loguru import logger
from sqlalchemy import Engine, TextClause, create_engine, text
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from app.core.exceptions import DatabaseConnectionError
from app.database.base import Base

if TYPE_CHECKING:
    from app.config.settings import Settings


class DatabaseManager:
    """Manages database connection engines and schema lifecycle."""

    def __init__(self, settings: "Settings") -> None:
        """Initialize database engine manager with settings.

        Args:
            settings: Initialized application settings.
        """
        self._settings = settings
        self._async_engine: AsyncEngine | None = None
        self._sync_engine: Engine | None = None

    @property
    def async_engine(self) -> AsyncEngine:
        """Return initialized AsyncEngine instance."""
        if self._async_engine is None:
            self.init_async_engine()
        assert self._async_engine is not None
        return self._async_engine

    def init_async_engine(self) -> AsyncEngine:
        """Initialize SQLAlchemy 2.0 Async Engine for SQLite."""
        if self._async_engine is not None:
            return self._async_engine

        try:
            logger.debug(f"Initializing Async Database Engine: {self._settings.database_url}")
            self._async_engine = create_async_engine(
                self._settings.database_url,
                echo=self._settings.database_echo,
                future=True,
            )
            return self._async_engine
        except Exception as err:
            logger.error(f"Failed to create async database engine: {err}")
            raise DatabaseConnectionError(
                f"Could not connect to database at {self._settings.database_url}",
                details={"error": str(err)},
            ) from err

    async def init_schema(self) -> None:
        """Create database tables defined in metadata if they do not exist."""
        try:
            async with self.async_engine.begin() as conn:
                logger.info("Initializing database schema tables...")
                await conn.run_sync(Base.metadata.create_all)
            logger.success("Database schema successfully initialized.")
        except Exception as err:
            logger.critical(f"Schema initialization failed: {err}")
            raise DatabaseConnectionError(
                "Failed to initialize database schema tables.",
                details={"error": str(err)},
            ) from err

    async def check_health(self) -> bool:
        """Execute test query to verify database connectivity.

        Returns:
            bool: True if query executes successfully, False otherwise.
        """
        try:
            async with self.async_engine.connect() as conn:
                query: TextClause = text("SELECT 1")
                result = await conn.execute(query)
                return result.scalar() == 1
        except Exception as err:
            logger.warning(f"Database health check failed: {err}")
            return False

    async def close(self) -> None:
        """Dispose async engine connection pool cleanly."""
        if self._async_engine is not None:
            logger.info("Disposing database connection engine...")
            await self._async_engine.dispose()
            self._async_engine = None
            logger.success("Database engine disposed.")


# Global Database Manager Singleton Holder
_db_manager: DatabaseManager | None = None


def get_db_manager(settings: "Settings") -> DatabaseManager:
    """Return singleton DatabaseManager instance."""
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager(settings)
    return _db_manager


async def init_schema() -> None:
    """Convenience helper to initialize database schema using default settings."""
    from app.config.settings import get_settings
    manager = get_db_manager(get_settings())
    await manager.init_schema()
