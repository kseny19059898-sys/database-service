"""
Unit tests for search-query action modules.

All repository I/O is replaced with AsyncMock so no database is required.
"""
from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest


# ---------------------------------------------------------------------------
# test_import_queries_deduplicates
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_import_queries_deduplicates(mock_cache):
    """
    import_queries must pass deduplicated queries to bulk_import and return
    {'created': N, 'duplicates': M}.
    The request schema deduplicates; sending the same query twice should
    result in only one unique query reaching the repo.
    """
    mock_session = MagicMock()
    duplicate_input = ["cats", "dogs", "cats"]  # "cats" appears twice

    with patch("app.actions.search_queries.import_queries.SearchQueriesRepo") as MockRepo:
        mock_repo_instance = AsyncMock()
        # Repo returns (created=2, duplicates=0) because the schema already
        # stripped the duplicate before handing off to the repo.
        mock_repo_instance.bulk_import.return_value = (2, 0)
        MockRepo.return_value = mock_repo_instance

        from app.actions.search_queries import import_queries

        result = await import_queries.execute(
            payload={"queries": duplicate_input},
            session=mock_session,
            cache=mock_cache,
        )

    # The call should have passed a deduplicated list
    call_args = mock_repo_instance.bulk_import.call_args
    passed_queries: list = call_args[0][0]
    assert len(passed_queries) == len(set(passed_queries)), (
        "Duplicate queries should have been removed before calling the repo"
    )
    assert "created" in result
    assert "duplicates" in result


# ---------------------------------------------------------------------------
# test_lock_next_returns_none_when_no_pending
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_lock_next_returns_none_when_no_pending(mock_cache):
    """When no pending query exists, lock_next should return {'query': None}."""
    mock_session = MagicMock()

    with patch("app.actions.search_queries.lock_next.SearchQueriesRepo") as MockRepo:
        mock_repo_instance = AsyncMock()
        mock_repo_instance.lock_next.return_value = None
        MockRepo.return_value = mock_repo_instance

        from app.actions.search_queries import lock_next

        result = await lock_next.execute(
            payload={"machine_id": 1},
            session=mock_session,
            cache=mock_cache,
        )

    assert result == {"query": None}
    mock_repo_instance.lock_next.assert_awaited_once_with(1)


# ---------------------------------------------------------------------------
# test_complete_query_success
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_complete_query_success(mock_cache):
    """complete action must return {'success': True} when a row is updated."""
    mock_session = MagicMock()

    with patch("app.actions.search_queries.complete.SearchQueriesRepo") as MockRepo:
        mock_repo_instance = AsyncMock()
        mock_repo_instance.complete.return_value = True
        MockRepo.return_value = mock_repo_instance

        from app.actions.search_queries import complete

        result = await complete.execute(
            payload={"query_id": 10, "machine_id": 1},
            session=mock_session,
            cache=mock_cache,
        )

    assert result == {"success": True}
    mock_repo_instance.complete.assert_awaited_once_with(10, 1)


# ---------------------------------------------------------------------------
# test_unlock_stale_returns_count
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_unlock_stale_returns_count(mock_cache):
    """unlock_stale action must return {'unlocked': <int>}."""
    mock_session = MagicMock()

    with patch("app.actions.search_queries.unlock_stale.SearchQueriesRepo") as MockRepo:
        mock_repo_instance = AsyncMock()
        mock_repo_instance.unlock_stale.return_value = 5
        MockRepo.return_value = mock_repo_instance

        from app.actions.search_queries import unlock_stale

        result = await unlock_stale.execute(
            payload={"timeout_hours": 2},
            session=mock_session,
            cache=mock_cache,
        )

    assert result == {"unlocked": 5}
    mock_repo_instance.unlock_stale.assert_awaited_once_with(2)
