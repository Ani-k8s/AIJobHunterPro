"""Ollama Local AI Provider Module.

Implements the AIProvider interface for interacting with local Ollama LLM servers.
Includes automatic model detection, health checking, timeout handling, retry logic,
and JSON generation support.
"""

import asyncio
import json
import time
from typing import Any

import httpx
from loguru import logger

from app.ai.providers.base import (
    AIGenerationError,
    AIModelNotFoundError,
    AIProvider,
    AIProviderConnectionError,
    LLMMessage,
    LLMResponse,
    ModelInfo,
)


class OllamaProvider(AIProvider):
    """Production-grade Local AI provider adapter for Ollama server."""

    def __init__(
        self,
        host_url: str = "http://localhost:11434",
        default_model: str = "llama3:8b",
        timeout_seconds: float = 60.0,
        max_retries: int = 3,
        retry_delay_seconds: float = 1.0,
    ) -> None:
        """Initialize OllamaProvider instance.

        Args:
            host_url: Base URL of the Ollama server (e.g. 'http://localhost:11434').
            default_model: Default model to use if none specified in call.
            timeout_seconds: HTTP request timeout in seconds.
            max_retries: Maximum number of retry attempts for transient network failures.
            retry_delay_seconds: Base delay between retries for exponential backoff.
        """
        self._host_url = host_url.rstrip("/")
        self._default_model = default_model
        self._timeout_seconds = timeout_seconds
        self._max_retries = max_retries
        self._retry_delay_seconds = retry_delay_seconds

    @property
    def provider_name(self) -> str:
        """Return provider identifier name."""
        return "Ollama"

    @property
    def default_model(self) -> str:
        """Return default configured model."""
        return self._default_model

    @property
    def host_url(self) -> str:
        """Return configured Ollama server base URL."""
        return self._host_url

    async def _send_request_with_retry(
        self,
        method: str,
        endpoint: str,
        json_payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Send HTTP request to Ollama endpoint with retry logic and exponential backoff.

        Args:
            method: HTTP method ('GET' or 'POST').
            endpoint: API path endpoint (e.g. '/api/tags').
            json_payload: Optional JSON body dictionary.

        Returns:
            dict[str, Any]: Parsed JSON response dictionary.

        Raises:
            AIProviderConnectionError: If all retry attempts fail due to network/timeout.
        """
        url = f"{self._host_url}{endpoint}"

        for attempt in range(1, self._max_retries + 1):
            try:
                async with httpx.AsyncClient(timeout=self._timeout_seconds) as client:
                    if method.upper() == "GET":
                        response = await client.get(url)
                    else:
                        response = await client.post(url, json=json_payload)

                    response.raise_for_status()
                    return response.json()  # type: ignore[no-any-return]

            except (httpx.ConnectError, httpx.TimeoutException, httpx.HTTPStatusError) as err:
                is_last_attempt = attempt == self._max_retries
                log_msg = (
                    f"Ollama request attempt {attempt}/{self._max_retries} failed for {url}: {err}"
                )

                if is_last_attempt:
                    logger.error(log_msg)
                    raise AIProviderConnectionError(
                        f"Failed to communicate with Ollama server at {url} after {self._max_retries} retries.",
                        provider_name=self.provider_name,
                        details={"endpoint": endpoint, "error": str(err)},
                    ) from err

                logger.warning(f"{log_msg}. Retrying in {self._retry_delay_seconds * attempt}s...")
                await asyncio.sleep(self._retry_delay_seconds * attempt)

        raise AIProviderConnectionError(
            f"Unreachable server state for {url}", provider_name=self.provider_name
        )

    async def check_health(self) -> bool:
        """Check if the local Ollama server is running and reachable."""
        try:
            # Endpoint /api/version or /api/tags checks server vitality
            data = await self._send_request_with_retry("GET", "/api/version")
            is_healthy = "version" in data
            if is_healthy:
                logger.debug(f"Ollama health check passed. Version: {data.get('version')}")
            return is_healthy
        except Exception as err:
            logger.warning(f"Ollama server health check failed: {err}")
            return False

    async def list_models(self) -> list[ModelInfo]:
        """Retrieve list of all locally installed models on the Ollama server."""
        try:
            data = await self._send_request_with_retry("GET", "/api/tags")
            raw_models: list[dict[str, Any]] = data.get("models", [])

            models: list[ModelInfo] = []
            for item in raw_models:
                info = ModelInfo(
                    name=item.get("name", "unknown"),
                    size_bytes=item.get("size"),
                    digest=item.get("digest"),
                    modified_at=item.get("modified_at"),
                    details=item.get("details", {}),
                )
                models.append(info)

            logger.info(f"Retrieved {len(models)} local Ollama models.")
            return models

        except AIProviderConnectionError:
            raise
        except Exception as err:
            logger.error(f"Failed to list Ollama models: {err}")
            raise AIProviderConnectionError(
                "Could not parse model list response from Ollama server.",
                provider_name=self.provider_name,
                details={"error": str(err)},
            ) from err

    async def is_model_available(self, model_name: str) -> bool:
        """Check if a specific model tag is available on the Ollama server."""
        try:
            models = await self.list_models()
            target_clean = model_name.lower().strip()
            return any(
                m.name.lower().strip() == target_clean
                or m.name.lower().split(":")[0] == target_clean
                for m in models
            )
        except Exception:
            return False

    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
        **kwargs: Any,
    ) -> LLMResponse:
        """Generate text completion using Ollama /api/generate endpoint."""
        target_model = model or self._default_model

        payload: dict[str, Any] = {
            "model": target_model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
            },
        }

        if system_prompt:
            payload["system"] = system_prompt
        if max_tokens:
            payload["options"]["num_predict"] = max_tokens

        payload["options"].update(kwargs.get("options", {}))

        start_time = time.perf_counter()
        logger.debug(f"Sending generate request to Ollama using model '{target_model}'...")

        data = await self._send_request_with_retry("POST", "/api/generate", json_payload=payload)
        elapsed = time.perf_counter() - start_time

        content = data.get("response", "")
        if not content and "error" in data:
            raise AIGenerationError(
                f"Ollama generation failed: {data['error']}",
                provider_name=self.provider_name,
            )

        return LLMResponse(
            content=content,
            model=target_model,
            provider=self.provider_name,
            prompt_tokens=data.get("prompt_eval_count"),
            completion_tokens=data.get("eval_count"),
            total_tokens=(
                (data.get("prompt_eval_count") or 0) + (data.get("eval_count") or 0)
            ) or None,
            duration_seconds=elapsed,
            raw_response=data,
        )

    async def chat(
        self,
        messages: list[LLMMessage],
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
        **kwargs: Any,
    ) -> LLMResponse:
        """Generate chat completion using Ollama /api/chat endpoint."""
        target_model = model or self._default_model

        formatted_messages = [msg.to_dict() for msg in messages]

        payload: dict[str, Any] = {
            "model": target_model,
            "messages": formatted_messages,
            "stream": False,
            "options": {
                "temperature": temperature,
            },
        }

        if max_tokens:
            payload["options"]["num_predict"] = max_tokens

        start_time = time.perf_counter()
        logger.debug(f"Sending chat request to Ollama using model '{target_model}'...")

        data = await self._send_request_with_retry("POST", "/api/chat", json_payload=payload)
        elapsed = time.perf_counter() - start_time

        message_obj = data.get("message", {})
        content = message_obj.get("content", "")

        return LLMResponse(
            content=content,
            model=target_model,
            provider=self.provider_name,
            prompt_tokens=data.get("prompt_eval_count"),
            completion_tokens=data.get("eval_count"),
            total_tokens=(
                (data.get("prompt_eval_count") or 0) + (data.get("eval_count") or 0)
            ) or None,
            duration_seconds=elapsed,
            raw_response=data,
        )

    async def generate_json(
        self,
        prompt: str,
        system_prompt: str | None = None,
        model: str | None = None,
        temperature: float = 0.2,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Generate structured JSON response by setting format='json' in Ollama request."""
        target_model = model or self._default_model

        json_system_prompt = (system_prompt or "") + "\nRespond strictly in valid JSON format."

        response = await self.generate(
            prompt=prompt,
            system_prompt=json_system_prompt.strip(),
            model=target_model,
            temperature=temperature,
            format="json",
            **kwargs,
        )

        try:
            parsed_json: dict[str, Any] = json.loads(response.content)
            return parsed_json
        except json.JSONDecodeError as err:
            logger.error(f"Failed to parse LLM JSON response: {response.content}")
            raise AIGenerationError(
                "Ollama response could not be parsed into valid JSON.",
                provider_name=self.provider_name,
                details={"raw_content": response.content, "error": str(err)},
            ) from err
