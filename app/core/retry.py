import asyncio
import functools
from typing import Any, Callable, Coroutine, Tuple, Type

from app.core.logging import get_logger

logger = get_logger(__name__)

_DEFAULT_EXCEPTIONS: Tuple[Type[Exception], ...] = (
    ConnectionRefusedError,
    TimeoutError,
    OSError,
)


def retry(
    max_attempts: int = 3,
    backoff_base: float = 0.1,
    exceptions: Tuple[Type[Exception], ...] = _DEFAULT_EXCEPTIONS,
) -> Callable:
    """Exponential-backoff retry decorator for async functions.

    Args:
        max_attempts: Maximum total attempts (including the first one).
        backoff_base: Base delay in seconds; actual delay = backoff_base * (2 ** attempt).
        exceptions: Exception types that trigger a retry.

    Example::

        @retry(max_attempts=3, backoff_base=0.1)
        async def fetch_data():
            ...
    """

    def decorator(func: Callable[..., Coroutine[Any, Any, Any]]) -> Callable[..., Coroutine[Any, Any, Any]]:
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exc: Exception | None = None
            for attempt in range(max_attempts):
                try:
                    return await func(*args, **kwargs)
                except exceptions as exc:  # type: ignore[misc]
                    last_exc = exc
                    if attempt < max_attempts - 1:
                        delay = backoff_base * (2 ** attempt)
                        logger.warning(
                            "retry: %s attempt %d/%d failed (%s: %s), retrying in %.2fs",
                            func.__qualname__,
                            attempt + 1,
                            max_attempts,
                            type(exc).__name__,
                            exc,
                            delay,
                        )
                        await asyncio.sleep(delay)
                    else:
                        logger.error(
                            "retry: %s exhausted all %d attempts, last error: %s: %s",
                            func.__qualname__,
                            max_attempts,
                            type(exc).__name__,
                            exc,
                        )
            raise last_exc  # type: ignore[misc]

        return wrapper

    return decorator
