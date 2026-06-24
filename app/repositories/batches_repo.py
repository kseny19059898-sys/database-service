from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func

from app.models.batch import Batch
from app.core.retry import retry


class BatchesRepo:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @retry(max_attempts=3, backoff_base=0.1)
    async def create(
        self,
        machine_id: int,
        source_type: str,
        source_video_id: str | None,
        search_query: str | None,
    ) -> UUID:
        """Create a batch and return its batch_id."""
        batch = Batch(
            machine_id=machine_id,
            source_type=source_type,
            source_video_id=source_video_id,
            search_query=search_query,
        )
        self.session.add(batch)
        await self.session.flush()
        return batch.id

    @retry(max_attempts=3, backoff_base=0.1)
    async def update_videos_count(self, batch_id: UUID, count: int) -> None:
        """Update videos_count after bulk insert."""
        await self.session.execute(
            update(Batch).where(Batch.id == batch_id).values(videos_count=count)
        )

    @retry(max_attempts=3, backoff_base=0.1)
    async def get_by_machine(self, machine_id: int, limit: int) -> list[Batch]:
        """Get batches for a machine, ordered by created_at DESC."""
        result = await self.session.execute(
            select(Batch)
            .where(Batch.machine_id == machine_id)
            .order_by(Batch.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())
