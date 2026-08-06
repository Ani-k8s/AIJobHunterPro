"""AI Runtime Health Monitoring Module.

Provides automated health checking, latency measurement, and vitality reporting
for local and remote AI server endpoints.
"""

import asyncio
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any

import httpx
from loguru import logger


class HealthStatus(str, Enum):
    """Health status classification for AI providers."""

    HEALTHY = "HEALTHY"
    DEGRADED = "DEGRADED"
    UNREACHABLE = "UNREACHABLE"
    UNKNOWN = "UNKNOWN"


@dataclass
class HealthCheckResult:
    """Dataclass holding detailed health check diagnostics."""

    status: HealthStatus
    host_url: str
    latency_ms: float | None = None
    server_version: str | None = None
    last_check_time: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    error_message: str | None = None
    details: dict[str, Any] = field(default_factory=dict)


class HealthMonitor:
    """Monitors vitality, responsiveness, and availability of AI provider endpoints."""

    def __init__(
        self,
        host_url: str = "http://localhost:11434",
        timeout_seconds: float = 5.0,
        max_retries: int = 2,
    ) -> None:
        """Initialize HealthMonitor.

        Args:
            host_url: Base host URL of the AI provider server.
            timeout_seconds: Ping request timeout in seconds.
            max_retries: Number of retry attempts before marking endpoint unreachable.
        """
        self.host_url = host_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries

    async def check_health(self) -> HealthCheckResult:
        """Ping the host endpoint, calculate latency, and determine health status.

        Returns:
            HealthCheckResult: Health diagnostic payload.
        """
        endpoint = f"{self.host_url}/api/version"
        start_time = time.perf_counter()

        for attempt in range(1, self.max_retries + 1):
            try:
                async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
                    response = await client.get(endpoint)
                    latency = (time.perf_counter() - start_time) * 1000.0

                    if response.status_code == 200:
                        data = response.json()
                        version = data.get("version", "unknown")
                        logger.debug(
                            f"Health check succeeded for {self.host_url} "
                            f"(Latency: {latency:.2f}ms, Version: {version})"
                        )
                        return HealthCheckResult(
                            status=HealthStatus.HEALTHY,
                            host_url=self.host_url,
                            latency_ms=round(latency, 2),
                            server_version=version,
                            details=data,
                        )

                    return HealthCheckResult(
                        status=HealthStatus.DEGRADED,
                        host_url=self.host_url,
                        latency_ms=round(latency, 2),
                        error_message=f"HTTP Status {response.status_code}",
                    )

            except (httpx.ConnectError, httpx.TimeoutException) as err:
                if attempt < self.max_retries:
                    await asyncio.sleep(0.5 * attempt)
                    continue

                latency = (time.perf_counter() - start_time) * 1000.0
                logger.warning(f"Health check unreachable for {self.host_url}: {err}")
                return HealthCheckResult(
                    status=HealthStatus.UNREACHABLE,
                    host_url=self.host_url,
                    latency_ms=round(latency, 2),
                    error_message=str(err),
                )

        return HealthCheckResult(
            status=HealthStatus.UNREACHABLE,
            host_url=self.host_url,
            error_message="Exhausted health check retry attempts.",
        )
