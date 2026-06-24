import time
from typing import Any, Callable

from faststream import BaseMiddleware

from app.core.logging import get_logger

logger = get_logger(__name__)


class LoggingMiddleware(BaseMiddleware):
    """FastStream middleware that logs request metadata and wall-clock duration."""

    async def on_receive(self) -> None:
        """Called when a raw message arrives."""
        self._start_time: float = time.monotonic()
        await super().on_receive()

    async def consume_scope(
        self,
        call_next: Callable[..., Any],
        msg: Any,
    ) -> Any:
        start = time.monotonic()

        # Try to extract RPC envelope fields — tolerate missing keys gracefully
        body: dict[str, Any] = {}
        try:
            body = msg.decoded_body if hasattr(msg, "decoded_body") else {}
        except Exception:  # noqa: BLE001
            pass

        request_id = body.get("request_id", "-")
        action = body.get("action", "-")
        caller_service = body.get("caller_service", "-")

        logger.info(
            "broker: incoming message | request_id=%s action=%s caller=%s",
            request_id,
            action,
            caller_service,
        )

        try:
            result = await call_next(msg)
        except Exception as exc:
            duration_ms = int((time.monotonic() - start) * 1000)
            logger.error(
                "broker: message failed | request_id=%s action=%s caller=%s duration_ms=%d error=%s",
                request_id,
                action,
                caller_service,
                duration_ms,
                exc,
            )
            raise

        duration_ms = int((time.monotonic() - start) * 1000)
        logger.info(
            "broker: message handled | request_id=%s action=%s caller=%s duration_ms=%d",
            request_id,
            action,
            caller_service,
            duration_ms,
        )
        return result
