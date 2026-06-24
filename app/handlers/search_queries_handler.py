from __future__ import annotations

import asyncio
import hashlib
import time

from faststream.rabbit import RabbitQueue
from faststream.rabbit.annotations import RabbitMessage

from app.broker.rabbit import broker
from app.schemas.base import RPCRequest, RPCResponse
from app.actions.search_queries.dispatcher import ACTIONS as SEARCH_QUERIES_ACTIONS
from app.auth.service_auth import verify_service
from app.core.exceptions import DatabaseServiceError, ServiceDegradedError, ActionNotFoundError
from app.core.circuit_breaker import postgres_breaker
from app.database.session import get_session
from app.cache.redis_client import get_cache
from app.core.logging import get_logger

logger = get_logger(__name__)

search_queries_queue = RabbitQueue("db.rpc.search_queries", durable=True)


async def search_queries_dispatch(action: str, payload: dict, session, cache=None) -> dict:
    """Thin dispatcher that mirrors the videos dispatcher interface."""
    if action not in SEARCH_QUERIES_ACTIONS:
        raise ActionNotFoundError(f"Unknown action: {action}")
    return await SEARCH_QUERIES_ACTIONS[action](payload, session, cache)


@broker.subscriber(search_queries_queue)
async def handle_search_queries(msg: dict, message: RabbitMessage) -> dict:
    start_ms = int(time.time() * 1000)
    request_id = "unknown"

    try:
        # Parse and validate request
        request = RPCRequest(**msg)
        request_id = request.request_id

        # Authenticate caller from headers (fall back to payload fields)
        headers = message.headers or {}
        service_id = headers.get("x-service-id", request.caller_service)
        service_secret = headers.get("x-service-secret", "")
        verify_service(service_id, service_secret, request.action)

        # Gate on circuit breaker state
        if not postgres_breaker.is_available():
            raise ServiceDegradedError("PostgreSQL circuit breaker is OPEN")

        # Execute the requested action
        async with get_session() as session:
            cache = get_cache()
            data = await search_queries_dispatch(
                request.action, request.payload, session, cache
            )

        duration_ms = int(time.time() * 1000) - start_ms

        # Fire-and-forget audit record
        payload_hash = hashlib.sha256(str(request.payload).encode()).hexdigest()[:64]
        asyncio.create_task(
            _audit_safe(service_id, request.action, payload_hash, duration_ms, "success")
        )

        return RPCResponse.success(request_id, data, duration_ms).model_dump()

    except DatabaseServiceError as e:
        duration_ms = int(time.time() * 1000) - start_ms
        logger.error("Action error in search_queries handler: %s - %s", e.code, e.message)
        return RPCResponse.error(
            request_id, e.code, e.message, duration_ms=duration_ms
        ).model_dump()
    except Exception as e:
        duration_ms = int(time.time() * 1000) - start_ms
        logger.exception("Unexpected error in search_queries handler: %s", e)
        return RPCResponse.error(
            request_id, "INTERNAL_ERROR", str(e), duration_ms=duration_ms
        ).model_dump()


async def _audit_safe(
    service_id: str,
    action: str,
    payload_hash: str,
    duration_ms: int,
    status: str,
) -> None:
    try:
        async with get_session() as session:
            from app.models.audit_log import AuditLog

            log = AuditLog(
                caller_service=service_id,
                action=action,
                payload_hash=payload_hash,
                duration_ms=duration_ms,
                status=status,
            )
            session.add(log)
    except Exception:
        pass
