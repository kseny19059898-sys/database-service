import asyncio
import hashlib
from typing import Any

from app.core.logging import get_logger

logger = get_logger(__name__)


def _hash_payload(payload: Any) -> str:
    """Return a 64-character SHA-256 hex digest of the payload string representation."""
    return hashlib.sha256(str(payload).encode()).hexdigest()[:64]


async def _write_audit(
    session: Any,
    caller_service: str,
    action: str,
    payload_hash: str,
    duration_ms: int,
    status: str,
) -> None:
    """Internal coroutine that writes one audit row. Errors are swallowed."""
    try:
        from app.models.audit_log import AuditLog  # local import to avoid circular deps

        audit_entry = AuditLog(
            caller_service=caller_service,
            action=action,
            payload_hash=payload_hash,
            duration_ms=duration_ms,
            status=status,
        )
        session.add(audit_entry)
        await session.commit()
    except Exception as exc:  # noqa: BLE001
        logger.error(
            "audit: failed to write audit log entry (caller=%s action=%s): %s",
            caller_service,
            action,
            exc,
        )


async def record_audit(
    session: Any,
    caller_service: str,
    action: str,
    payload: Any,
    duration_ms: int,
    status: str,
) -> None:
    """Fire-and-forget audit log writer.

    Computes the payload hash and schedules the DB write as a background task
    so it never blocks the caller's response path.

    Args:
        session: An async SQLAlchemy session.
        caller_service: Name of the service that issued the request.
        action: The RPC action name.
        payload: Original request payload (will be hashed, never stored raw).
        duration_ms: How long the request took in milliseconds.
        status: "success" or "error".
    """
    payload_hash = _hash_payload(payload)
    asyncio.create_task(
        _write_audit(session, caller_service, action, payload_hash, duration_ms, status)
    )
