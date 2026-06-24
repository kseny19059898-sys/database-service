from __future__ import annotations
import asyncio
import functools
from typing import Callable, Tuple, Type


def retry(
    max_attempts: int = 3,
    base_delay: float = 1.0,
    exceptions: Tuple[Type[Exception], ...] = (Exception,),
):
    """
    Decorator that retries an async function with exponential backoff.

    Usage:
        @retry(max_attempts=3, base_delay=1.0, exceptions=(TimeoutError,))
        async def my_func(): ...
    """
    def decorator(func: Callable):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            last_exc: Exception | None = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return await func(*args, **kwargs)
                except exceptions as exc:
                    last_exc = exc
                    if attempt == max_attempts:
                        break
                    delay = base_delay * (2 ** (attempt - 1))
                    await asyncio.sleep(delay)
            raise last_exc
        return wrapper
    return decorator
