from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.requests.search_query_requests import CompleteQueryRequest
from app.repositories.search_queries_repo import SearchQueriesRepo


async def execute(payload: dict, session: AsyncSession, cache=None) -> dict:
    req = CompleteQueryRequest.model_validate(payload)
    success = await SearchQueriesRepo(session).complete(req.query_id, req.machine_id)
    return {"success": success}
