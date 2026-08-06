"""Base AI Agent Module.

Defines the abstract BaseAgent class that all specialized AI agents (ResumeAgent,
ATSAgent, CoverLetterAgent) will extend. Follows the Dependency Inversion Principle.
"""

from abc import ABC, abstractmethod
from typing import Any

from loguru import logger

from app.ai.providers.base import AIProvider, LLMResponse


class BaseAgent(ABC):
    """Abstract base class for domain-specific AI agents.

    Delegates LLM operations to an injected AIProvider strategy instance.
    """

    def __init__(
        self,
        provider: AIProvider,
        agent_name: str | None = None,
        description: str | None = None,
    ) -> None:
        """Initialize BaseAgent with dependency-injected AIProvider.

        Args:
            provider: Concrete AIProvider implementation (e.g. OllamaProvider).
            agent_name: Optional custom name for the agent instance.
            description: Optional description of the agent's purpose.
        """
        self._provider = provider
        self._agent_name = agent_name or self.__class__.__name__
        self._description = description or "Domain AI Agent"

    @property
    def agent_name(self) -> str:
        """Return the agent name."""
        return self._agent_name

    @property
    def description(self) -> str:
        """Return the agent description."""
        return self._description

    @property
    def provider(self) -> AIProvider:
        """Return the underlying injected AI provider instance."""
        return self._provider

    async def verify_provider_ready(self) -> bool:
        """Verify if the injected AI provider is active and healthy.

        Returns:
            bool: True if provider health check passes, False otherwise.
        """
        logger.debug(f"[{self.agent_name}] Verifying AI provider vitality...")
        is_healthy = await self._provider.check_health()
        if not is_healthy:
            logger.warning(
                f"[{self.agent_name}] Injected AI provider '{self._provider.provider_name}' is unreachable."
            )
        return is_healthy

    async def run_llm_task(
        self,
        prompt: str,
        system_prompt: str | None = None,
        json_mode: bool = False,
        temperature: float = 0.7,
        **kwargs: Any,
    ) -> LLMResponse | dict[str, Any]:
        """Execute prompt against injected AI provider.

        Args:
            prompt: Text prompt to execute.
            system_prompt: Optional system instruction prompt.
            json_mode: If True, requests structured JSON response.
            temperature: Sampling temperature.
            **kwargs: Additional provider-specific parameters.

        Returns:
            LLMResponse | dict[str, Any]: Raw response object or parsed JSON dictionary.
        """
        logger.info(
            f"[{self.agent_name}] Executing LLM task via {self._provider.provider_name} "
            f"(json_mode={json_mode}, temp={temperature})..."
        )

        if json_mode:
            return await self._provider.generate_json(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=temperature,
                **kwargs,
            )

        return await self._provider.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=temperature,
            **kwargs,
        )

    @abstractmethod
    async def execute(self, input_data: Any) -> Any:
        """Execute the agent's core domain task workflow.

        Must be implemented by concrete agent subclasses (e.g., ResumeTailorAgent).

        Args:
            input_data: Input data payload required for agent execution.

        Returns:
            Any: Structured result of agent execution.
        """
