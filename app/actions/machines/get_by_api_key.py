from __future__ import annotations

import json

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.requests.machine_requests import GetMachineByApiKeyRequest
from app.schemas.responses.machine_responses import MachineResponse
from app.repositories.machines_repo import MachinesRepo


async def execute(payload: dict, session: AsyncSession, cache=None) -> dict:
    req = GetMachineByApiKeyRequest.model_validate(payload)
    api_key = req.api_key

    cache_key = f"machine:api_key:{api_key}"

    if cache is not None:
        cached = await cache.get(cache_key)
        if cached is not None:
            return json.loads(cached)

    machine = await MachinesRepo(session).get_by_api_key(api_key)

    result = {
        "machine": MachineResponse.model_validate(machine).model_dump(mode="json")
        if machine is not None
        else None
    }

    if cache is not None and machine is not None:
        await cache.set(cache_key, json.dumps(result), ex=600)

    return result
