"""AI Module Package.

Root namespace for Local and Cloud AI Infrastructure, AI Runtime Management,
Agent Orchestration, Prompt Management, and Provider Adapters.
"""

from app.ai.agents.base_agent import BaseAgent
from app.ai.prompts import PromptTemplateLoader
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
from app.ai.runtime import (
    AIRuntimeError,
    AIRuntimeManager,
    DiagnosticReport,
    HardwareSpecs,
    HealthCheckResult,
    HealthMonitor,
    HealthStatus,
    InsufficientRAMError,
    ModelRecommendation,
    ModelRegistry,
    ModelSelectionError,
    OllamaNotInstalledError,
    SystemDiagnostics,
)

__all__ = [
    # Providers
    "AIProvider",
    "OllamaProvider",
    "LLMMessage",
    "LLMResponse",
    "ModelInfo",
    "AIProviderError",
    "AIProviderConnectionError",
    "AIModelNotFoundError",
    "AIGenerationError",
    # Agents & Prompts
    "BaseAgent",
    "PromptTemplateLoader",
    # Runtime Management
    "AIRuntimeManager",
    "HealthMonitor",
    "HealthStatus",
    "HealthCheckResult",
    "ModelRegistry",
    "ModelRecommendation",
    "SystemDiagnostics",
    "DiagnosticReport",
    "HardwareSpecs",
    "AIRuntimeError",
    "OllamaNotInstalledError",
    "InsufficientRAMError",
    "ModelSelectionError",
]
