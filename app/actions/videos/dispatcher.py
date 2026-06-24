from __future__ import annotations

from typing import Callable

from app.actions.videos import insert_batch
from app.actions.videos import get_video_by_id
from app.actions.videos import get_existing_ids
from app.actions.videos import get_visited_ids
from app.actions.videos import mark_visited
from app.actions.videos import get_counts
from app.actions.videos import get_batches
from app.core.exceptions import ActionNotFoundError


ACTION_MAP: dict[str, Callable] = {
    "insert_videos_batch": insert_batch.execute,
    "get_video_by_id": get_video_by_id.execute,
    "get_existing_video_ids": get_existing_ids.execute,
    "get_visited_video_ids": get_visited_ids.execute,
    "mark_video_visited": mark_visited.execute,
    "get_videos_count": get_counts.execute,
    "get_batches_by_machine": get_batches.execute,
}


async def dispatch(action: str, payload: dict, session, cache=None) -> dict:
    if action not in ACTION_MAP:
        raise ActionNotFoundError(f"Unknown action: {action}")
    return await ACTION_MAP[action](payload, session, cache)
