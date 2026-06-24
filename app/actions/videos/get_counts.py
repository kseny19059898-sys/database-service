from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.videos_repo import VideosRepo


async def execute(payload: dict, session: AsyncSession, cache=None) -> dict:
    count = await VideosRepo(session).get_count()
    return {"count": count}
