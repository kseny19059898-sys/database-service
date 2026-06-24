from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class ImportQueriesRequest(BaseModel):
    queries: list[str]

    @field_validator("queries", mode="before")
    @classmethod
    def validate_and_deduplicate(cls, v: list[str]) -> list[str]:
        seen: set[str] = set()
        result: list[str] = []
        for item in v:
            if len(item) > 500:
                raise ValueError(
                    f"Query exceeds maximum length of 500 characters: {item[:60]!r}..."
                )
            if item not in seen:
                seen.add(item)
                result.append(item)
        return result


class LockNextRequest(BaseModel):
    machine_id: int


class CompleteQueryRequest(BaseModel):
    query_id: int
    machine_id: int


class ReleaseQueryRequest(BaseModel):
    query_id: int
    machine_id: int


class UnlockStaleRequest(BaseModel):
    timeout_hours: int = 2


class ListQueriesRequest(BaseModel):
    status: Literal["pending", "in_progress", "done"] | None = None
    limit: int = 100
    offset: int = 0


class GetQueryStatsRequest(BaseModel):
    pass
