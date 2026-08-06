"""Async retry decorator with exponential back-off and jitter.

Provides a single reusable ``@retry_async`` decorator for any awaitable
function that may encounter transient failures (network, timeouts, etc.).
"""

from __future__ import annotations

import asyncio
import random
from functools import wraps
from typing import Any, Callable, Coroutine, TypeVar

from loguru import logger

F = TypeVar("F", bound=Callable[..., Coroutine[Any, Any, Any]])

DEFAULT_MAX_RETRIES: int = 3
DEFAULT_BASE_DELAY: float = 0.5


def retry_async(
    *,
    max_retries: int = DEFAULT_MAX_RETRIES,
    base_delay: float = DEFAULT_BASE_DELAY,
    jitter: bool = True,
    retryable_exceptions: tuple[type[BaseException], ...] = (Exception,),
) -> Callable[[F], F]:
    """Return a decorator that retries an async function on failure.

    Args:
        max_retries: Maximum number of retry attempts after the first call.
        base_delay: Initial back-off delay in seconds (doubled each attempt).
        jitter: If ``True``, add random noise to delay to prevent thundering herd.
        retryable_exceptions: Tuple of exception types that trigger a retry.

    Returns:
        Decorator wrapping the target async function.
    """

    def decorator(func: F) -> F:
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exc: BaseException | None = None
            for attempt in range(1, max_retries + 2):  # +2 so attempt 1 = first call
                try:
                    return await func(*args, **kwargs)
                except retryable_exceptions as exc:
                    last_exc = exc
                    if attempt > max_retries:
                        logger.error(
                            f"Retry exhausted for {func.__qualname__} "
                            f"after {max_retries} retries: {exc}"
                        )
                        raise
                    delay = base_delay * (2 ** (attempt - 1))
                    if jitter:
                        delay += random.uniform(0, base_delay)
                    logger.warning(
                        f"Retry {attempt}/{max_retries} for {func.__qualname__} "
                        f"in {delay:.2f}s — {exc}"
                    )
                    await asyncio.sleep(delay)
            raise last_exc  # type: ignore[misc]

        return wrapper  # type: ignore[return-value]

    return decorator
