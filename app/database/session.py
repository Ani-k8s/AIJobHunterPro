"""Database Session Management Module.

Provides SQLAlchemy 2.0 async session factory and transaction-managed
context managers for database operations.
"""

from collections.abc import AsyncGenerator
from typing import TYPE_CHECKING

from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.exceptions import DatabaseError
from app.database.database import get_db_manager

if TYPE_CHECKING:
    from app.config.settings import Settings


def get_async_session_factory(settings: "Settings") -> async_sessionmaker[AsyncSession]:
    """Return an async_sessionmaker instance bound to the application engine."""
    db_manager = get_db_manager(settings)
    return async_sessionmaker(
        bind=db_manager.async_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
        autocommit=False,
    )


async def get_async_session(settings: "Settings") -> AsyncGenerator[AsyncSession, None]:
    """Yield an async database session with automatic transaction commit/rollback lifecycle.

    Yields:
        AsyncSession: Active SQLAlchemy async session.

    Raises:
        DatabaseError: Encapsulates database execution failure during transaction.
    """
    session_factory = get_async_session_factory(settings)
    async with session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception as err:
            await session.rollback()
            logger.error(f"Database session transaction failed and was rolled back: {err}")
            raise DatabaseError(
                "Transaction failed due to underlying database error.",
                details={"error": str(err)},
            ) from err
        finally:
            await session.close()
