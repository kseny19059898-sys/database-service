from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class MachineResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    api_key: str
    is_active: bool
    created_at: datetime
    last_seen_at: datetime | None
    total_videos_uploaded: int
    total_queries_processed: int


class CreateMachineResponse(BaseModel):
    id: int
    api_key: str


class GetMachineResponse(BaseModel):
    machine: MachineResponse | None


class ListMachinesResponse(BaseModel):
    machines: list[MachineResponse]
    total: int


class UpdateMachineResponse(BaseModel):
    success: bool


class HeartbeatResponse(BaseModel):
    success: bool


class IncrementStatsResponse(BaseModel):
    success: bool
