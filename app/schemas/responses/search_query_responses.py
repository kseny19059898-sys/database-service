from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


class SearchQueryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    query: str
    status: Literal["pending", "in_progress", "done"]
    locked_by_machine_id: int | None
    locked_at: datetime | None
    completed_at: datetime | None
    created_at: datetime
    priority: int


class ImportQueriesResponse(BaseModel):
    created: int
    duplicates: int


class LockNextResponse(BaseModel):
    query: SearchQueryResponse | None


class CompleteQueryResponse(BaseModel):
    success: bool


class ReleaseQueryResponse(BaseModel):
    success: bool


class UnlockStaleResponse(BaseModel):
    unlocked: int


class ListQueriesResponse(BaseModel):
    queries: list[SearchQueryResponse]
    total: int


class GetQueryStatsResponse(BaseModel):
    pending: int
    in_progress: int
    done: int
