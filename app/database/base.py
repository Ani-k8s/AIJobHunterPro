"""Database Declarative Base Module.

Provides SQLAlchemy 2.0 DeclarativeBase parent class with enterprise audit timestamps,
primary key fields, and object representation helpers.
"""

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import DateTime, Integer
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def utc_now() -> datetime:
    """Return timezone-aware current UTC datetime."""
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    """Base declarative class for all SQLAlchemy domain models in AI Job Hunter Pro."""

    # Universal Primary Key
    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True, index=True
    )

    # Universal Audit Columns
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )

    def to_dict(self) -> dict[str, Any]:
        """Convert ORM model attributes into a serializable python dictionary."""
        return {
            column.name: getattr(self, column.name)
            for column in self.__table__.columns
        }

    def __repr__(self) -> str:
        """Provide readable string representation of the model instance."""
        attrs = ", ".join(
            f"{key}={value!r}" for key, value in self.to_dict().items()
        )
        return f"<{self.__class__.__name__}({attrs})>"
