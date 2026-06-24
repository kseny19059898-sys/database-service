from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.batches_repo import BatchesRepo
from app.schemas.requests.video_requests import GetBatchesByMachineRequest
from app.schemas.responses.video_responses import BatchResponse


async def execute(payload: dict, session: AsyncSession, cache=None) -> dict:
    req = GetBatchesByMachineRequest(**payload)
    batches = await BatchesRepo(session).get_by_machine(req.machine_id, req.limit)
    return {"batches": [BatchResponse.model_validate(b).model_dump(mode="json") for b in batches]}
