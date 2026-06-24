from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class VideoData(BaseModel):
    video_id: str = Field(..., max_length=20)
    title: str | None = None
    views_count: int | None = None
    views_raw: str | None = Field(None, max_length=50)
    channel_name: str | None = Field(None, max_length=255)
    is_russian: bool = False
    thumbnail_url: str | None = None


class BatchMetadata(BaseModel):
    machine_id: int
    source_type: Literal["recommendation", "search"]
    source_video_id: str | None = None
    search_query: str | None = None
    parsed_at: datetime | None = None


class InsertBatchRequest(BaseModel):
    batch_metadata: BatchMetadata
    videos: list[VideoData] = Field(..., min_length=1)


class GetVideoByIdRequest(BaseModel):
    video_id: str


class GetExistingVideoIdsRequest(BaseModel):
    video_ids: list[str] = Field(..., max_length=10000)


class GetVisitedVideoIdsRequest(BaseModel):
    limit: int = 10000


class MarkVideoVisitedRequest(BaseModel):
    video_id: str
    machine_id: int
    visited_at: datetime | None = None


class GetVideosCountRequest(BaseModel):
    pass


class GetBatchesByMachineRequest(BaseModel):
    machine_id: int
    limit: int = 100
