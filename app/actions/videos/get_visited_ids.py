from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.visited_videos_repo import VisitedVideosRepo
from app.schemas.requests.video_requests import GetVisitedVideoIdsRequest


async def execute(payload: dict, session: AsyncSession, cache=None) -> dict:
    req = GetVisitedVideoIdsRequest(**payload)
    ids = await VisitedVideosRepo(session).get_all_ids(req.limit)
    return {"ids": ids}
