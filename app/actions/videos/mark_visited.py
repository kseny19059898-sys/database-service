from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.visited_videos_repo import VisitedVideosRepo
from app.schemas.requests.video_requests import MarkVideoVisitedRequest


async def execute(payload: dict, session: AsyncSession, cache=None) -> dict:
    req = MarkVideoVisitedRequest(**payload)
    await VisitedVideosRepo(session).mark_visited(req.video_id, req.machine_id, req.visited_at)
    return {"success": True}
