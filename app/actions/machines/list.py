from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.requests.machine_requests import ListMachinesRequest
from app.schemas.responses.machine_responses import MachineResponse
from app.repositories.machines_repo import MachinesRepo


async def execute(payload: dict, session: AsyncSession, cache=None) -> dict:
    req = ListMachinesRequest.model_validate(payload)

    machines, total = await MachinesRepo(session).list_all(req.limit, req.offset)

    return {
        "machines": [
            MachineResponse.model_validate(m).model_dump(mode="json") for m in machines
        ],
        "total": total,
    }
