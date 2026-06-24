from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, text

from app.models.video import Video
from app.core.retry import retry


class VideosRepo:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @retry(max_attempts=3, backoff_base=0.1)
    async def bulk_insert(self, videos_data: list[dict]) -> int:
        """Bulk insert videos and return count inserted."""
        if not videos_data:
            return 0

        await self.session.execute(
            text(
                "INSERT INTO video_ingestion.videos "
                "(batch_id, video_id, title, views_count, views_raw, channel_name, "
                "is_russian, thumbnail_id, machine_id, parsed_at) "
                "VALUES "
                "(:batch_id, :video_id, :title, :views_count, :views_raw, :channel_name, "
                ":is_russian, :thumbnail_id, :machine_id, :parsed_at)"
            ),
            videos_data,
        )
        return len(videos_data)

    @retry(max_attempts=3, backoff_base=0.1)
    async def get_by_video_id(self, video_id: str) -> Video | None:
        """Return a single Video row by its video_id, or None."""
        result = await self.session.execute(
            select(Video).where(Video.video_id == video_id).limit(1)
        )
        return result.scalar_one_or_none()

    @retry(max_attempts=3, backoff_base=0.1)
    async def get_existing_ids(self, video_ids: list[str]) -> list[str]:
        """Return which video_ids already exist in the videos table."""
        if not video_ids:
            return []

        result = await self.session.execute(
            select(Video.video_id).distinct().where(
                Video.video_id.in_(video_ids)
            )
        )
        return list(result.scalars().all())

    @retry(max_attempts=3, backoff_base=0.1)
    async def get_count(self) -> int:
        """Return total number of rows in videos table."""
        result = await self.session.execute(
            select(func.count()).select_from(Video)
        )
        return result.scalar_one()
