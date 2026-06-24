from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.core.retry import retry


class ChannelIndexRepo:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @retry(max_attempts=3, backoff_base=0.1)
    async def upsert_batch(self, channel_updates: list[dict]) -> None:
        """Upsert channel stats.

        Each dict must have: channel_name, is_russian, count.
        On conflict increments total_videos_count and updates last_seen_at.
        """
        if not channel_updates:
            return

        await self.session.execute(
            text(
                "INSERT INTO video_ingestion.channel_index "
                "(channel_name, is_russian, total_videos_count, first_seen_at, last_seen_at) "
                "VALUES (:channel_name, :is_russian, :count, NOW(), NOW()) "
                "ON CONFLICT (channel_name) DO UPDATE SET "
                "  total_videos_count = channel_index.total_videos_count + EXCLUDED.total_videos_count, "
                "  last_seen_at = GREATEST(channel_index.last_seen_at, EXCLUDED.last_seen_at), "
                "  is_russian = EXCLUDED.is_russian"
            ),
            channel_updates,
        )
