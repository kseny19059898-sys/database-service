from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.search_queries_repo import SearchQueriesRepo


async def execute(payload: dict, session: AsyncSession, cache=None) -> dict:
    stats = await SearchQueriesRepo(session).get_stats()
    return {
        "pending": stats.get("pending", 0),
        "in_progress": stats.get("in_progress", 0),
        "done": stats.get("done", 0),
    }
