from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.videos_repo import VideosRepo
from app.schemas.requests.video_requests import GetVideoByIdRequest
from app.schemas.responses.video_responses import VideoResponse


async def execute(payload: dict, session: AsyncSession, cache=None) -> dict:
    req = GetVideoByIdRequest(**payload)
    video = await VideosRepo(session).get_by_video_id(req.video_id)
    if video is None:
        return {"video": None}
    return {"video": VideoResponse.model_validate(video).model_dump(mode="json")}
