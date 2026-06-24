from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: dict[str, Any] = {}


class RPCRequest(BaseModel):
    request_id: str
    caller_service: str
    caller_instance: str = ""
    action: str
    payload: dict[str, Any] = {}
    timeout_ms: int = 30000


class RPCResponse(BaseModel):
    request_id: str
    status: Literal["success", "error"]
    data: dict[str, Any] | None = None
    error: ErrorDetail | None = None
    duration_ms: int = 0

    @classmethod
    def success(
        cls,
        request_id: str,
        data: dict[str, Any],
        duration_ms: int = 0,
    ) -> "RPCResponse":
        return cls(
            request_id=request_id,
            status="success",
            data=data,
            duration_ms=duration_ms,
        )

    @classmethod
    def error(
        cls,
        request_id: str,
        code: str,
        message: str,
        details: dict[str, Any] | None = None,
        duration_ms: int = 0,
    ) -> "RPCResponse":
        return cls(
            request_id=request_id,
            status="error",
            error=ErrorDetail(
                code=code,
                message=message,
                details=details or {},
            ),
            duration_ms=duration_ms,
        )
