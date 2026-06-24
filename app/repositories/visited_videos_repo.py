from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text

from app.models.visited_video import VisitedVideo
from app.core.retry import retry


class VisitedVideosRepo:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @retry(max_attempts=3, backoff_base=0.1)
    async def mark_visited(
        self,
        video_id: str,
        machine_id: int,
        visited_at: datetime | None = None,
    ) -> bool:
        """Mark a video as visited. Return True if newly inserted, False if already existed."""
        result = await self.session.execute(
            text(
                "INSERT INTO video_ingestion.visited_videos (video_id, machine_id, visited_at) "
                "VALUES (:video_id, :machine_id, COALESCE(:visited_at, NOW())) "
                "ON CONFLICT (video_id) DO NOTHING"
            ),
            {
                "video_id": video_id,
                "machine_id": machine_id,
                "visited_at": visited_at,
            },
        )
        return result.rowcount == 1

    @retry(max_attempts=3, backoff_base=0.1)
    async def get_all_ids(self, limit: int) -> list[str]:
        """Return video_ids ordered by visited_at DESC up to limit."""
        result = await self.session.execute(
            select(VisitedVideo.video_id)
            .order_by(VisitedVideo.visited_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())
