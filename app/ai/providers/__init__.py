"""AI Providers Package.

Exposes abstract AIProvider contract, data models, custom exceptions,
and concrete provider implementations (e.g. OllamaProvider).
"""

from app.ai.providers.base import (
    AIGenerationError,
    AIModelNotFoundError,
    AIProvider,
    AIProviderConnectionError,
    AIProviderError,
    LLMMessage,
    LLMResponse,
    ModelInfo,
)
from app.ai.providers.ollama import OllamaProvider

__all__ = [
    "AIProvider",
    "OllamaProvider",
    "LLMMessage",
    "LLMResponse",
    "ModelInfo",
    "AIProviderError",
    "AIProviderConnectionError",
    "AIModelNotFoundError",
    "AIGenerationError",
]
