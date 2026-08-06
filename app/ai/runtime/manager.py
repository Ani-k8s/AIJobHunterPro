"""AI Runtime Manager Module.

Serves as the main facade for managing Local AI runtime, provider discovery,
model verification, system diagnostics, and hardware recommendation workflows.
"""

import os
from typing import TYPE_CHECKING, Any

from loguru import logger

from app.ai.providers.base import AIProviderError, ModelInfo
from app.ai.providers.ollama import OllamaProvider
from app.ai.runtime.diagnostics import DiagnosticReport, SystemDiagnostics
from app.ai.runtime.health import HealthCheckResult, HealthMonitor, HealthStatus
from app.ai.runtime.model_registry import ModelRecommendation, ModelRegistry

if TYPE_CHECKING:
    from app.config.settings import Settings


# ==============================================================================
# Custom AI Runtime Exceptions
# ==============================================================================

class AIRuntimeError(Exception):
    """Base exception for AI Runtime Manager operations."""

    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}


class OllamaNotInstalledError(AIRuntimeError):
    """Raised when Ollama CLI binary or server instance is not detected."""


class InsufficientRAMError(AIRuntimeError):
    """Raised when system RAM is insufficient for execution of selected LLM."""


class ModelSelectionError(AIRuntimeError):
    """Raised when selected LLM model cannot be verified or found."""


# ==============================================================================
# AI Runtime Manager Facade
# ==============================================================================

class AIRuntimeManager:
    """Central orchestrator managing AI provider discovery, diagnostics, and model selection."""

    def __init__(
        self,
        settings: "Settings | None" = None,
        custom_host_url: str | None = None,
    ) -> None:
        """Initialize AIRuntimeManager.

        Args:
            settings: Optional application Settings instance.
            custom_host_url: Optional host URL override.
        """
        self._settings = settings
        self._host_url = self._resolve_host_url(custom_host_url)
        self._health_monitor = HealthMonitor(host_url=self._host_url)
        self._model_registry = ModelRegistry()
        self._active_provider: OllamaProvider | None = None
        self._last_diagnostics: DiagnosticReport | None = None

    def _resolve_host_url(self, custom_host_url: str | None) -> str:
        """Resolve Ollama host URL from explicitly passed value, env vars, or default."""
        if custom_host_url:
            return custom_host_url
        if self._settings and hasattr(self._settings, "ollama_host") and getattr(self._settings, "ollama_host"):
            return str(getattr(self._settings, "ollama_host"))
        # Check standard Ollama env variable
        env_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
        if not env_host.startswith("http://") and not env_host.startswith("https://"):
            env_host = f"http://{env_host}"
        return env_host

    @property
    def host_url(self) -> str:
        """Return resolved host URL."""
        return self._host_url

    async def get_provider(self, model_name: str | None = None) -> OllamaProvider:
        """Return active OllamaProvider instance bound to target model.

        Args:
            model_name: Optional target model override.

        Returns:
            OllamaProvider: Configured AI provider strategy instance.
        """
        if self._active_provider is None or model_name is not None:
            target_model = model_name or "llama3:8b"
            self._active_provider = OllamaProvider(
                host_url=self._host_url,
                default_model=target_model,
            )
        return self._active_provider

    async def initialize_runtime(self) -> DiagnosticReport:
        """Execute complete diagnostic audit, detect installation, models, and RAM.

        Returns:
            DiagnosticReport: Detailed system diagnostic report.

        Raises:
            OllamaNotInstalledError: If Ollama CLI and HTTP endpoint are both missing.
        """
        logger.info(f"Initializing AI Runtime audit for endpoint: [bold cyan]{self._host_url}[/bold cyan]")

        # 1. Collect Hardware Specifications & CLI detection
        hw_specs = SystemDiagnostics.collect_hardware_specs()

        # 2. Perform Endpoint Health Check
        health_result = await self._health_monitor.check_health()

        # 3. Handle Unreachable State
        if health_result.status == HealthStatus.UNREACHABLE:
            if not hw_specs.is_ollama_cli_installed:
                msg = (
                    f"Ollama server is unreachable at '{self._host_url}' and Ollama CLI binary "
                    "was not found on PATH. Please install Ollama from https://ollama.com."
                )
                logger.error(msg)
                raise OllamaNotInstalledError(msg, details={"host_url": self._host_url})

            msg = f"Ollama CLI is installed, but server is not running at {self._host_url}."
            logger.warning(msg)

        # 4. Fetch Installed Models if Server is Reachable
        installed_model_objects: list[ModelInfo] = []
        installed_names: list[str] = []

        if health_result.status in (HealthStatus.HEALTHY, HealthStatus.DEGRADED):
            try:
                provider = await self.get_provider()
                installed_model_objects = await provider.list_models()
                installed_names = [m.name for m in installed_model_objects]
            except AIProviderError as err:
                logger.warning(f"Failed to fetch model tags from server: {err}")

        # 5. Calculate Model Recommendation based on System RAM & Installed Models
        recommendation: ModelRecommendation = self._model_registry.recommend_best_model(
            installed_models=installed_model_objects,
            available_ram_gb=hw_specs.available_ram_gb,
        )

        is_ready = (
            health_result.status == HealthStatus.HEALTHY
            and len(installed_names) > 0
        )

        summary_text = (
            f"AI Runtime {'READY' if is_ready else 'DEGRADED'}. "
            f"Health: {health_result.status.value}. Installed Models: {len(installed_names)}. "
            f"Available RAM: {hw_specs.available_ram_gb:.1f}GB. Recommended: {recommendation.recommended_model}"
        )

        report = DiagnosticReport(
            hardware=hw_specs,
            health=health_result,
            installed_models=installed_names,
            recommended_model=recommendation.recommended_model,
            active_model=recommendation.recommended_model,
            is_ready=is_ready,
            diagnostic_summary=summary_text,
            details={
                "recommendation_reasoning": recommendation.reasoning,
                "recommendation_is_installed": recommendation.is_installed,
            },
        )

        self._last_diagnostics = report
        logger.info(summary_text)
        return report

    async def ensure_model_ready(self, model_name: str | None = None) -> str:
        """Verify that a specific or recommended model exists and is ready for inference.

        Args:
            model_name: Optional requested model name tag.

        Returns:
            str: Verified model tag name.

        Raises:
            ModelSelectionError: If specified model is not installed or available.
        """
        report = await self.initialize_runtime()
        target_model = model_name or report.recommended_model

        if not target_model:
            raise ModelSelectionError("No model specified and could not generate a recommendation.")

        if target_model not in report.installed_models:
            # Check partial tag match
            match_found = any(
                target_model.lower() in m.lower() for m in report.installed_models
            )
            if not match_found:
                raise ModelSelectionError(
                    f"Model '{target_model}' is not installed on Ollama server at {self._host_url}. "
                    f"Available models: {report.installed_models}. Run 'ollama pull {target_model}' first.",
                    details={"requested_model": target_model, "installed_models": report.installed_models},
                )

        logger.success(f"Verified model '{target_model}' is ready for execution.")
        return target_model
