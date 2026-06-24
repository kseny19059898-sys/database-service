from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.requests.search_query_requests import ListQueriesRequest
from app.schemas.responses.search_query_responses import SearchQueryResponse
from app.repositories.search_queries_repo import SearchQueriesRepo


async def execute(payload: dict, session: AsyncSession, cache=None) -> dict:
    req = ListQueriesRequest.model_validate(payload)
    queries, total = await SearchQueriesRepo(session).list_queries(
        req.status, req.limit, req.offset
    )
    return {
        "queries": [
            SearchQueryResponse.model_validate(q).model_dump(mode="json")
            for q in queries
        ],
        "total": total,
    }
