from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.requests.machine_requests import HeartbeatRequest
from app.repositories.machines_repo import MachinesRepo


async def execute(payload: dict, session: AsyncSession, cache=None) -> dict:
    req = HeartbeatRequest.model_validate(payload)

    success = await MachinesRepo(session).update_heartbeat(req.machine_id)

    if cache is not None:
        await cache.delete(f"machine:{req.machine_id}")

    return {"success": success}
