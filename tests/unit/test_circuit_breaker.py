"""
Unit tests for the CircuitBreaker.
"""
from __future__ import annotations

from unittest.mock import AsyncMock, patch
import time

import pytest

from app.core.circuit_breaker import CircuitBreaker, CircuitState
from app.core.exceptions import ServiceDegradedError


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_breaker(name: str = "test") -> CircuitBreaker:
    """Return a fresh CircuitBreaker with default thresholds."""
    return CircuitBreaker(name)


# ---------------------------------------------------------------------------
# test_circuit_stays_closed_under_threshold
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_circuit_stays_closed_under_threshold():
    """
    Fewer failures than FAILURE_THRESHOLD must keep the circuit CLOSED and
    allow subsequent calls through.
    """
    breaker = _make_breaker()
    assert breaker._state == CircuitState.CLOSED

    failing_func = AsyncMock(side_effect=ConnectionRefusedError("conn refused"))

    # Trigger failures below the threshold (default threshold = 5)
    for _ in range(breaker.FAILURE_THRESHOLD - 1):
        with pytest.raises(ConnectionRefusedError):
            await breaker.call(failing_func)

    # Circuit should still be CLOSED
    assert breaker._state == CircuitState.CLOSED, (
        f"Expected CLOSED but got {breaker._state}"
    )

    # A successful call should complete normally
    success_func = AsyncMock(return_value="ok")
    result = await breaker.call(success_func)
    assert result == "ok"
    assert breaker._state == CircuitState.CLOSED


# ---------------------------------------------------------------------------
# test_circuit_opens_after_threshold_failures
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_circuit_opens_after_threshold_failures():
    """
    Exactly FAILURE_THRESHOLD consecutive failures must transition the
    circuit to OPEN and subsequent calls must raise ServiceDegradedError.
    """
    breaker = _make_breaker()

    failing_func = AsyncMock(side_effect=ConnectionRefusedError("conn refused"))

    for _ in range(breaker.FAILURE_THRESHOLD):
        with pytest.raises(ConnectionRefusedError):
            await breaker.call(failing_func)

    assert breaker._state == CircuitState.OPEN, (
        f"Expected OPEN after {breaker.FAILURE_THRESHOLD} failures but got {breaker._state}"
    )

    # Further calls must be rejected immediately
    with pytest.raises(ServiceDegradedError):
        await breaker.call(AsyncMock(return_value="should not run"))


# ---------------------------------------------------------------------------
# test_circuit_half_opens_after_timeout
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_circuit_half_opens_after_timeout():
    """
    After RECOVERY_TIMEOUT seconds have elapsed, an OPEN circuit should
    transition to HALF_OPEN and allow a probe call through.
    """
    breaker = _make_breaker()

    # Trip the circuit
    failing_func = AsyncMock(side_effect=ConnectionRefusedError("conn refused"))
    for _ in range(breaker.FAILURE_THRESHOLD):
        with pytest.raises(ConnectionRefusedError):
            await breaker.call(failing_func)

    assert breaker._state == CircuitState.OPEN

    # Simulate the recovery timeout having elapsed by rewinding _last_failure_time
    past_time = time.monotonic() - (breaker.RECOVERY_TIMEOUT + 1)
    breaker._last_failure_time = past_time

    # is_available() should now return True (transitions to HALF_OPEN on next call)
    assert breaker.is_available() is True

    # A successful probe call should close the circuit
    probe_func = AsyncMock(return_value="probe_ok")
    result = await breaker.call(probe_func)

    assert result == "probe_ok"
    assert breaker._state == CircuitState.CLOSED, (
        f"Successful probe should close the circuit, got {breaker._state}"
    )
