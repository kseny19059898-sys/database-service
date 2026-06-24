from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.requests.search_query_requests import UnlockStaleRequest
from app.repositories.search_queries_repo import SearchQueriesRepo


async def execute(payload: dict, session: AsyncSession, cache=None) -> dict:
    req = UnlockStaleRequest.model_validate(payload)
    unlocked = await SearchQueriesRepo(session).unlock_stale(req.timeout_hours)
    return {"unlocked": unlocked}
