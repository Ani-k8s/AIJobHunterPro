"""Base AI Provider Module.

Defines the abstract interface, data transfer objects (DTOs), and custom exceptions
for all Local and Cloud AI providers in AI Job Hunter Pro.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


# ==============================================================================
# Custom AI Exception Hierarchy
# ==============================================================================

class AIProviderError(Exception):
    """Base exception for all AI provider errors."""

    def __init__(
        self,
        message: str,
        provider_name: str = "Unknown",
        details: dict[str, Any] | None = None,
    ) -> None:
        """Initialize AIProviderError.

        Args:
            message: Human-readable error message.
            provider_name: Name of the AI provider (e.g., Ollama, OpenAI).
            details: Optional contextual metadata dictionary.
        """
        super().__init__(message)
        self.message = message
        self.provider_name = provider_name
        self.details = details or {}

    def __str__(self) -> str:
        if self.details:
            return f"[{self.provider_name}] {self.message} | Details: {self.details}"
        return f"[{self.provider_name}] {self.message}"


class AIProviderConnectionError(AIProviderError):
    """Raised when connecting to the AI provider endpoint fails or times out."""


class AIModelNotFoundError(AIProviderError):
    """Raised when a requested model is not installed or available on the provider."""


class AIGenerationError(AIProviderError):
    """Raised when text/chat generation or parsing fails."""


# ==============================================================================
# Data Transfer Objects (DTOs)
# ==============================================================================

@dataclass
class LLMMessage:
    """Represents a single message in a chat conversation."""

    role: str  # "system", "user", "assistant"
    content: str
    name: str | None = None

    def to_dict(self) -> dict[str, str]:
        """Convert message to dictionary format expected by LLM APIs."""
        payload = {"role": self.role, "content": self.content}
        if self.name:
            payload["name"] = self.name
        return payload


@dataclass
class ModelInfo:
    """Metadata describing an available LLM model."""

    name: str
    size_bytes: int | None = None
    digest: str | None = None
    modified_at: str | None = None
    details: dict[str, Any] = field(default_factory=dict)


@dataclass
class LLMResponse:
    """Unified response object returned by AI providers."""

    content: str
    model: str
    provider: str
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None
    duration_seconds: float | None = None
    raw_response: dict[str, Any] | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


# ==============================================================================
# Abstract AI Provider Interface
# ==============================================================================

class AIProvider(ABC):
    """Abstract Base Class defining the contract for all AI Providers.

    Follows the Strategy Pattern and Dependency Inversion Principle.
    """

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return the unique identifier name of the provider."""

    @property
    @abstractmethod
    def default_model(self) -> str:
        """Return the default model name configured for this provider."""

    @property
    @abstractmethod
    def host_url(self) -> str:
        """Return the base API URL endpoint of the provider."""

    @abstractmethod
    async def check_health(self) -> bool:
        """Check if the AI provider server is running and reachable.

        Returns:
            bool: True if the endpoint is healthy, False otherwise.
        """

    @abstractmethod
    async def list_models(self) -> list[ModelInfo]:
        """Retrieve list of all models installed and available on the provider.

        Returns:
            list[ModelInfo]: List of available model info objects.

        Raises:
            AIProviderConnectionError: If server connection fails.
        """

    @abstractmethod
    async def is_model_available(self, model_name: str) -> bool:
        """Check if a specific model is downloaded and ready to serve.

        Args:
            model_name: Name of the model (e.g. 'llama3:8b', 'mistral').

        Returns:
            bool: True if model exists locally/on server, False otherwise.
        """

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
        **kwargs: Any,
    ) -> LLMResponse:
        """Generate text completion for a single prompt.

        Args:
            prompt: User input prompt text.
            system_prompt: Optional system instruction prompt.
            model: Optional model override. Defaults to provider default.
            temperature: Sampling temperature (0.0 to 1.0).
            max_tokens: Maximum tokens to generate.
            **kwargs: Additional provider-specific generation parameters.

        Returns:
            LLMResponse: Unified response DTO.

        Raises:
            AIProviderConnectionError: On network connectivity failure.
            AIModelNotFoundError: If requested model is not available.
            AIGenerationError: On LLM execution failure.
        """

    @abstractmethod
    async def chat(
        self,
        messages: list[LLMMessage],
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
        **kwargs: Any,
    ) -> LLMResponse:
        """Generate response for a multi-turn chat conversation.

        Args:
            messages: List of structured conversation messages.
            model: Optional model override.
            temperature: Sampling temperature.
            max_tokens: Maximum tokens to generate.
            **kwargs: Additional provider-specific parameters.

        Returns:
            LLMResponse: Unified response DTO.

        Raises:
            AIProviderConnectionError: On network connectivity failure.
            AIModelNotFoundError: If requested model is not available.
            AIGenerationError: On LLM execution failure.
        """

    @abstractmethod
    async def generate_json(
        self,
        prompt: str,
        system_prompt: str | None = None,
        model: str | None = None,
        temperature: float = 0.2,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Generate structured JSON response.

        Args:
            prompt: Input text prompt.
            system_prompt: Optional system instruction.
            model: Optional model override.
            temperature: Sampling temperature (typically lower for structured JSON).
            **kwargs: Additional provider-specific parameters.

        Returns:
            dict[str, Any]: Parsed JSON dictionary response.

        Raises:
            AIGenerationError: If response cannot be parsed as valid JSON.
        """
