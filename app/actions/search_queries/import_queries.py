from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.requests.search_query_requests import ImportQueriesRequest
from app.repositories.search_queries_repo import SearchQueriesRepo


async def execute(payload: dict, session: AsyncSession, cache=None) -> dict:
    req = ImportQueriesRequest.model_validate(payload)
    # validator already deduplicates, but the spec calls for explicit uniqueness
    unique_queries = list(dict.fromkeys(req.queries))
    created, duplicates = await SearchQueriesRepo(session).bulk_import(unique_queries)
    return {"created": created, "duplicates": duplicates}
