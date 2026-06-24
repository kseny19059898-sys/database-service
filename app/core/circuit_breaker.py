import asyncio
import time
from enum import Enum
from typing import Any, Callable, Coroutine

from app.core.exceptions import ServiceDegradedError
from app.core.logging import get_logger

logger = get_logger(__name__)


class CircuitState(Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


class CircuitBreaker:
    FAILURE_THRESHOLD: int = 5
    RECOVERY_TIMEOUT: float = 60.0  # seconds

    def __init__(self, name: str) -> None:
        self.name = name
        self._state = CircuitState.CLOSED
        self._failure_count = 0
        self._last_failure_time: float | None = None
        self._lock = asyncio.Lock()

    # ------------------------------------------------------------------
    # Public helpers
    # ------------------------------------------------------------------

    def is_available(self) -> bool:
        """Return True when the circuit allows calls through."""
        if self._state == CircuitState.CLOSED:
            return True
        if self._state == CircuitState.OPEN:
            if self._should_attempt_reset():
                return True  # will transition to HALF_OPEN on next call
            return False
        # HALF_OPEN – one probe call is allowed
        return True

    # ------------------------------------------------------------------
    # Core call wrapper
    # ------------------------------------------------------------------

    async def call(self, func: Callable[..., Coroutine[Any, Any, Any]], *args: Any, **kwargs: Any) -> Any:
        async with self._lock:
            if self._state == CircuitState.OPEN:
                if self._should_attempt_reset():
                    logger.info("CircuitBreaker[%s]: transitioning OPEN -> HALF_OPEN", self.name)
                    self._state = CircuitState.HALF_OPEN
                else:
                    raise ServiceDegradedError(
                        f"Circuit breaker '{self.name}' is OPEN — service unavailable"
                    )

        try:
            result = await func(*args, **kwargs)
        except Exception as exc:
            if self._is_failure(exc):
                await self._on_failure()
                raise
            # Non-circuit-breaking exception — propagate without tripping
            raise

        await self._on_success()
        return result

    # ------------------------------------------------------------------
    # Decorator / callable support
    # ------------------------------------------------------------------

    def __call__(self, func: Callable[..., Coroutine[Any, Any, Any]]) -> Callable[..., Coroutine[Any, Any, Any]]:
        """Allow using CircuitBreaker instance as a decorator."""
        import functools

        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            return await self.call(func, *args, **kwargs)

        return wrapper

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _is_failure(self, exc: BaseException) -> bool:
        return isinstance(exc, (ConnectionRefusedError, TimeoutError, OSError))

    def _should_attempt_reset(self) -> bool:
        if self._last_failure_time is None:
            return False
        return (time.monotonic() - self._last_failure_time) >= self.RECOVERY_TIMEOUT

    async def _on_failure(self) -> None:
        async with self._lock:
            self._failure_count += 1
            self._last_failure_time = time.monotonic()
            logger.warning(
                "CircuitBreaker[%s]: failure #%d recorded (state=%s)",
                self.name,
                self._failure_count,
                self._state.value,
            )
            if self._state == CircuitState.HALF_OPEN:
                logger.warning("CircuitBreaker[%s]: probe failed, reopening circuit", self.name)
                self._state = CircuitState.OPEN
            elif self._failure_count >= self.FAILURE_THRESHOLD:
                logger.error(
                    "CircuitBreaker[%s]: threshold reached (%d failures), opening circuit",
                    self.name,
                    self._failure_count,
                )
                self._state = CircuitState.OPEN

    async def _on_success(self) -> None:
        async with self._lock:
            if self._state == CircuitState.HALF_OPEN:
                logger.info("CircuitBreaker[%s]: probe succeeded, closing circuit", self.name)
            self._state = CircuitState.CLOSED
            self._failure_count = 0
            self._last_failure_time = None


# Module-level singletons
postgres_breaker = CircuitBreaker("postgres")
redis_breaker = CircuitBreaker("redis")
