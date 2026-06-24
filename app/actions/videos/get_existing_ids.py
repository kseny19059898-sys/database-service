from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.videos_repo import VideosRepo
from app.schemas.requests.video_requests import GetExistingVideoIdsRequest


async def execute(payload: dict, session: AsyncSession, cache=None) -> dict:
    req = GetExistingVideoIdsRequest(**payload)
    existing = await VideosRepo(session).get_existing_ids(req.video_ids)
    return {"existing": existing}
