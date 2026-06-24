from __future__ import annotations

import secrets

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.requests.machine_requests import CreateMachineRequest
from app.repositories.machines_repo import MachinesRepo


async def execute(payload: dict, session: AsyncSession, cache=None) -> dict:
    req = CreateMachineRequest.model_validate(payload)

    api_key = "yp_" + secrets.token_urlsafe(32)
    machine = await MachinesRepo(session).create(req.name, api_key)

    if cache is not None:
        await cache.delete_pattern("machine:api_key:*")

    return {"id": machine.id, "api_key": machine.api_key}
