from __future__ import annotations

from pydantic import BaseModel, Field


class CreateMachineRequest(BaseModel):
    name: str = Field(..., max_length=255)


class GetMachineRequest(BaseModel):
    machine_id: int


class GetMachineByApiKeyRequest(BaseModel):
    api_key: str


class ListMachinesRequest(BaseModel):
    limit: int = Field(100, le=1000)
    offset: int = 0


class UpdateMachineRequest(BaseModel):
    machine_id: int
    is_active: bool


class HeartbeatRequest(BaseModel):
    machine_id: int


class IncrementStatsRequest(BaseModel):
    machine_id: int
    videos: int = 0
    queries: int = 0
