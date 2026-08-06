"""Application Exceptions Module.

Defines custom exception hierarchy for AI Job Hunter Pro following clean architecture.
Allows granular error handling across configuration, database, lifecycle, and service layers.
"""

from typing import Any


class AIJobHunterError(Exception):
    """Base exception class for all AI Job Hunter Pro application errors."""

    def __init__(
        self,
        message: str,
        code: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        """Initialize AIJobHunterError exception.

        Args:
            message: Human-readable error description.
            code: Optional error classification code.
            details: Optional dictionary containing error context or payload.
        """
        super().__init__(message)
        self.message = message
        self.code = code or self.__class__.__name__
        self.details = details or {}

    def __str__(self) -> str:
        if self.details:
            return f"[{self.code}] {self.message} | Context: {self.details}"
        return f"[{self.code}] {self.message}"


class ConfigurationError(AIJobHunterError):
    """Raised when application configuration or environment variables fail validation."""


class DatabaseError(AIJobHunterError):
    """Base exception raised for database operation failures."""


class DatabaseConnectionError(DatabaseError):
    """Raised when connecting to the database or initializing schema fails."""


class ServiceInitializationError(AIJobHunterError):
    """Raised when an application core service fails to boot up."""


class LifecycleError(AIJobHunterError):
    """Raised when application startup or shutdown hooks encounter critical errors."""


class ValidationError(AIJobHunterError):
    """Raised when domain entities or input schemas fail validation."""


class ResourceNotFoundError(AIJobHunterError):
    """Raised when a requested resource, file, or entity cannot be found."""
