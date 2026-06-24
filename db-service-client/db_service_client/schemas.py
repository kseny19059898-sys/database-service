from __future__ import annotations
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class VideoData(BaseModel):
    video_id: str
    title: Optional[str] = None
    views_count: Optional[int] = None
    views_raw: Optional[str] = None
    channel_name: Optional[str] = None
    is_russian: Optional[bool] = None
    thumbnail_url: Optional[str] = None
    parsed_at: Optional[datetime] = None


class BatchMetadata(BaseModel):
    machine_id: int
    source_type: str
    source_video_id: Optional[str] = None
    search_query: Optional[str] = None
    parsed_at: Optional[datetime] = None


class InsertBatchResponse(BaseModel):
    batch_id: int
    accepted: int
    duplicates: int


class MachineData(BaseModel):
    id: int
    name: str
    api_key: str
    is_active: bool
    created_at: Optional[datetime] = None
    last_seen_at: Optional[datetime] = None
    total_videos_uploaded: int = 0
    total_queries_processed: int = 0


class CreateMachineResponse(BaseModel):
    id: int
    api_key: str


class SearchQueryData(BaseModel):
    id: int
    query: str
    status: str
    locked_by_machine_id: Optional[int] = None
    locked_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    priority: int = 0


class LockNextResponse(BaseModel):
    query: Optional[SearchQueryData] = None


class ImportQueriesResponse(BaseModel):
    created: int
    duplicates: int


class GetStatsResponse(BaseModel):
    pending: int
    in_progress: int
    done: int
