from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.requests.search_query_requests import LockNextRequest
from app.schemas.responses.search_query_responses import SearchQueryResponse
from app.repositories.search_queries_repo import SearchQueriesRepo


async def execute(payload: dict, session: AsyncSession, cache=None) -> dict:
    req = LockNextRequest.model_validate(payload)
    query = await SearchQueriesRepo(session).lock_next(req.machine_id)
    if query is None:
        return {"query": None}
    return {"query": SearchQueryResponse.model_validate(query).model_dump(mode="json")}
