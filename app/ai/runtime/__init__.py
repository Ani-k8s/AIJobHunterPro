"""AI Runtime Management Package.

Provides runtime detection, health checks, model verification, system diagnostics,
RAM checking, and automated model recommendation for Ollama AI infrastructure.
"""

from app.ai.runtime.diagnostics import DiagnosticReport, HardwareSpecs, SystemDiagnostics
from app.ai.runtime.health import HealthCheckResult, HealthMonitor, HealthStatus
from app.ai.runtime.manager import (
    AIRuntimeError,
    AIRuntimeManager,
    InsufficientRAMError,
    ModelSelectionError,
    OllamaNotInstalledError,
)
from app.ai.runtime.model_registry import ModelRecommendation, ModelRegistry

__all__ = [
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
