from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class VideoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    batch_id: UUID
    video_id: str
    title: str | None = None
    views_count: int | None = None
    views_raw: str | None = None
    channel_name: str | None = None
    is_russian: bool
    thumbnail_id: int | None = None
    machine_id: int
    parsed_at: datetime | None = None
    created_at: datetime


class BatchResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    machine_id: int
    source_type: Literal["recommendation", "search"]
    source_video_id: str | None = None
    search_query: str | None = None
    videos_count: int
    created_at: datetime


class InsertBatchResponse(BaseModel):
    batch_id: str  # UUID as string
    accepted: int
    duplicates: int


class GetVideoResponse(BaseModel):
    video: VideoResponse | None


class GetExistingVideoIdsResponse(BaseModel):
    existing: list[str]


class GetVisitedVideoIdsResponse(BaseModel):
    ids: list[str]


class MarkVideoVisitedResponse(BaseModel):
    success: bool


class GetVideosCountResponse(BaseModel):
    count: int


class GetBatchesByMachineResponse(BaseModel):
    batches: list[BatchResponse]
