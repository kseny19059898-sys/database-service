from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func, text

from app.models.search_query import SearchQuery
from app.core.retry import retry


class SearchQueriesRepo:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @retry(max_attempts=3, backoff_base=0.1)
    async def bulk_import(self, queries: list[str]) -> tuple[int, int]:
        """INSERT ON CONFLICT DO NOTHING. Return (created, duplicates)."""
        if not queries:
            return 0, 0

        result = await self.session.execute(
            text(
                "INSERT INTO search_queries.search_queries (query) "
                "SELECT unnest(:queries::text[]) "
                "ON CONFLICT (query) DO NOTHING"
            ),
            {"queries": queries},
        )
        created = result.rowcount
        duplicates = len(queries) - created
        return created, duplicates

    @retry(max_attempts=3, backoff_base=0.1)
    async def lock_next(self, machine_id: int) -> SearchQuery | None:
        """Atomically lock the next pending query using SELECT FOR UPDATE SKIP LOCKED."""
        result = await self.session.execute(
            select(SearchQuery)
            .where(SearchQuery.status == "pending")
            .order_by(SearchQuery.priority.desc(), SearchQuery.created_at.asc())
            .limit(1)
            .with_for_update(skip_locked=True)
        )
        query = result.scalar_one_or_none()
        if query is None:
            return None

        await self.session.execute(
            update(SearchQuery)
            .where(SearchQuery.id == query.id)
            .values(
                status="in_progress",
                locked_by_machine_id=machine_id,
                locked_at=func.now(),
            )
        )
        await self.session.refresh(query)
        return query

    @retry(max_attempts=3, backoff_base=0.1)
    async def complete(self, query_id: int, machine_id: int) -> bool:
        """Mark query as done. Return True if a row was updated."""
        result = await self.session.execute(
            update(SearchQuery)
            .where(
                SearchQuery.id == query_id,
                SearchQuery.locked_by_machine_id == machine_id,
            )
            .values(status="done", completed_at=func.now())
        )
        return result.rowcount == 1

    @retry(max_attempts=3, backoff_base=0.1)
    async def release(self, query_id: int, machine_id: int) -> bool:
        """Release a locked query back to pending. Return True if a row was updated."""
        result = await self.session.execute(
            update(SearchQuery)
            .where(
                SearchQuery.id == query_id,
                SearchQuery.locked_by_machine_id == machine_id,
            )
            .values(
                status="pending",
                locked_by_machine_id=None,
                locked_at=None,
            )
        )
        return result.rowcount == 1

    @retry(max_attempts=3, backoff_base=0.1)
    async def unlock_stale(self, timeout_hours: int) -> int:
        """Reset in_progress queries that have been locked longer than timeout_hours."""
        result = await self.session.execute(
            text(
                "UPDATE search_queries.search_queries "
                "SET status = 'pending', locked_by_machine_id = NULL, locked_at = NULL "
                "WHERE status = 'in_progress' "
                "AND locked_at < NOW() - INTERVAL ':hours hours'"
            ),
            {"hours": timeout_hours},
        )
        return result.rowcount

    @retry(max_attempts=3, backoff_base=0.1)
    async def list_queries(
        self,
        status: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> tuple[list[SearchQuery], int]:
        """Return (queries, total_count) with optional status filter."""
        base_filter = (
            [SearchQuery.status == status] if status is not None else []
        )

        total_result = await self.session.execute(
            select(func.count())
            .select_from(SearchQuery)
            .where(*base_filter)
        )
        total = total_result.scalar_one()

        rows_result = await self.session.execute(
            select(SearchQuery)
            .where(*base_filter)
            .order_by(SearchQuery.priority.desc(), SearchQuery.created_at.asc())
            .limit(limit)
            .offset(offset)
        )
        rows = list(rows_result.scalars().all())
        return rows, total

    @retry(max_attempts=3, backoff_base=0.1)
    async def get_stats(self) -> dict:
        """Return counts grouped by status: {pending: N, in_progress: N, done: N}."""
        result = await self.session.execute(
            select(SearchQuery.status, func.count().label("cnt"))
            .group_by(SearchQuery.status)
        )
        rows = result.all()
        stats: dict[str, int] = {"pending": 0, "in_progress": 0, "done": 0}
        for row in rows:
            stats[row.status] = row.cnt
        return stats
