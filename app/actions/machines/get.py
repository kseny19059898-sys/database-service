from __future__ import annotations

import json

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.requests.machine_requests import GetMachineRequest
from app.schemas.responses.machine_responses import MachineResponse
from app.repositories.machines_repo import MachinesRepo


async def execute(payload: dict, session: AsyncSession, cache=None) -> dict:
    req = GetMachineRequest.model_validate(payload)
    machine_id = req.machine_id

    cache_key = f"machine:{machine_id}"

    if cache is not None:
        cached = await cache.get(cache_key)
        if cached is not None:
            return json.loads(cached)

    machine = await MachinesRepo(session).get_by_id(machine_id)

    result = {
        "machine": MachineResponse.model_validate(machine).model_dump(mode="json")
        if machine is not None
        else None
    }

    if cache is not None and machine is not None:
        await cache.set(cache_key, json.dumps(result), ex=300)

    return result
