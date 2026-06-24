from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.requests.machine_requests import IncrementStatsRequest
from app.repositories.machines_repo import MachinesRepo


async def execute(payload: dict, session: AsyncSession, cache=None) -> dict:
    req = IncrementStatsRequest.model_validate(payload)

    success = await MachinesRepo(session).increment_stats(
        req.machine_id, req.videos, req.queries
    )

    if cache is not None:
        await cache.delete(f"machine:{req.machine_id}")

    return {"success": success}
