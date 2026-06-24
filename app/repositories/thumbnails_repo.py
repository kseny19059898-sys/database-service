from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text

from app.models.thumbnail import Thumbnail
from app.core.retry import retry


class ThumbnailsRepo:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @retry(max_attempts=3, backoff_base=0.1)
    async def upsert_many(self, urls: list[str]) -> dict[str, int]:
        """Insert thumbnails, ON CONFLICT DO NOTHING, return {url: id} mapping."""
        if not urls:
            return {}

        unique_urls = list(dict.fromkeys(urls))

        await self.session.execute(
            text(
                "INSERT INTO video_ingestion.thumbnails (url) "
                "SELECT unnest(:urls::text[]) "
                "ON CONFLICT (url) DO NOTHING"
            ),
            {"urls": unique_urls},
        )

        result = await self.session.execute(
            select(Thumbnail.id, Thumbnail.url).where(Thumbnail.url.in_(unique_urls))
        )
        rows = result.all()
        return {row.url: row.id for row in rows}
