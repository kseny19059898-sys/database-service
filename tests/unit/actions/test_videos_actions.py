"""
Unit tests for video-related action modules.

All repository I/O is replaced with AsyncMock so no database is required.
"""
from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest


# ---------------------------------------------------------------------------
# test_get_existing_ids_returns_empty_for_new_ids
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_get_existing_ids_returns_empty_for_new_ids(mock_cache):
    """
    When none of the supplied video_ids exist in the DB the action should
    return an empty list under the 'existing' key.
    """
    mock_session = MagicMock()

    with patch(
        "app.actions.videos.get_existing_ids.VideosRepo"
    ) as MockRepo:
        mock_repo_instance = AsyncMock()
        mock_repo_instance.get_existing_ids.return_value = []
        MockRepo.return_value = mock_repo_instance

        from app.actions.videos import get_existing_ids

        result = await get_existing_ids.execute(
            payload={"video_ids": ["abc123", "def456"]},
            session=mock_session,
            cache=mock_cache,
        )

    assert result == {"existing": []}
    mock_repo_instance.get_existing_ids.assert_awaited_once_with(["abc123", "def456"])


# ---------------------------------------------------------------------------
# test_get_videos_count_returns_integer
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_get_videos_count_returns_integer(mock_cache):
    """The get_counts action should return {'count': <int>}."""
    mock_session = MagicMock()

    with patch(
        "app.actions.videos.get_counts.VideosRepo"
    ) as MockRepo:
        mock_repo_instance = AsyncMock()
        mock_repo_instance.get_count.return_value = 42
        MockRepo.return_value = mock_repo_instance

        from app.actions.videos import get_counts

        result = await get_counts.execute(
            payload={},
            session=mock_session,
            cache=mock_cache,
        )

    assert isinstance(result["count"], int)
    assert result["count"] == 42


# ---------------------------------------------------------------------------
# test_mark_video_visited_returns_success
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_mark_video_visited_returns_success(mock_cache):
    """mark_visited action must return {'success': True}."""
    mock_session = MagicMock()

    with patch(
        "app.actions.videos.mark_visited.VisitedVideosRepo"
    ) as MockRepo:
        mock_repo_instance = AsyncMock()
        mock_repo_instance.mark_visited.return_value = True
        MockRepo.return_value = mock_repo_instance

        from app.actions.videos import mark_visited

        result = await mark_visited.execute(
            payload={"video_id": "abc123", "machine_id": 1},
            session=mock_session,
            cache=mock_cache,
        )

    assert result == {"success": True}
    mock_repo_instance.mark_visited.assert_awaited_once()


# ---------------------------------------------------------------------------
# test_get_visited_ids_returns_list
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_get_visited_ids_returns_list(mock_cache):
    """get_visited_ids action should return a list of string ids."""
    mock_session = MagicMock()
    expected_ids = ["vid1", "vid2", "vid3"]

    with patch(
        "app.actions.videos.get_visited_ids.VisitedVideosRepo"
    ) as MockRepo:
        mock_repo_instance = AsyncMock()
        mock_repo_instance.get_all_ids.return_value = expected_ids
        MockRepo.return_value = mock_repo_instance

        from app.actions.videos import get_visited_ids

        result = await get_visited_ids.execute(
            payload={"limit": 100},
            session=mock_session,
            cache=mock_cache,
        )

    assert result == {"ids": expected_ids}
    assert isinstance(result["ids"], list)
