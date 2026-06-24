"""
Unit tests for machine-related action modules.

All repository and cache I/O is replaced with AsyncMock / MagicMock.
"""
from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest


# ---------------------------------------------------------------------------
# test_create_machine_generates_api_key_with_yp_prefix
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_create_machine_generates_api_key_with_yp_prefix(mock_cache):
    """
    create action must persist the machine and return an api_key that starts
    with the 'yp_' prefix.
    """
    mock_session = MagicMock()

    mock_machine = MagicMock()
    mock_machine.id = 7
    mock_machine.api_key = None  # will be overwritten inside execute

    with patch("app.actions.machines.create.MachinesRepo") as MockRepo:
        mock_repo_instance = AsyncMock()

        # Capture the api_key passed to create() so we can assert its format
        async def fake_create(name: str, api_key: str):
            mock_machine.api_key = api_key
            return mock_machine

        mock_repo_instance.create.side_effect = fake_create
        MockRepo.return_value = mock_repo_instance

        from app.actions.machines import create

        result = await create.execute(
            payload={"name": "my-machine"},
            session=mock_session,
            cache=mock_cache,
        )

    assert result["id"] == 7
    assert result["api_key"].startswith("yp_"), (
        f"api_key should start with 'yp_', got: {result['api_key']!r}"
    )


# ---------------------------------------------------------------------------
# test_get_machine_returns_none_for_unknown_id
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_get_machine_returns_none_for_unknown_id(mock_cache):
    """
    get action should return {'machine': None} when the machine is not found.
    """
    mock_session = MagicMock()

    with patch("app.actions.machines.get.MachinesRepo") as MockRepo:
        mock_repo_instance = AsyncMock()
        mock_repo_instance.get_by_id.return_value = None
        MockRepo.return_value = mock_repo_instance

        from app.actions.machines import get

        result = await get.execute(
            payload={"machine_id": 9999},
            session=mock_session,
            cache=mock_cache,
        )

    assert result == {"machine": None}


# ---------------------------------------------------------------------------
# test_heartbeat_returns_success
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_heartbeat_returns_success(mock_cache):
    """heartbeat action must return {'success': True} on a matched update."""
    mock_session = MagicMock()

    with patch("app.actions.machines.heartbeat.MachinesRepo") as MockRepo:
        mock_repo_instance = AsyncMock()
        mock_repo_instance.update_heartbeat.return_value = True
        MockRepo.return_value = mock_repo_instance

        from app.actions.machines import heartbeat

        result = await heartbeat.execute(
            payload={"machine_id": 1},
            session=mock_session,
            cache=mock_cache,
        )

    assert result == {"success": True}
    mock_repo_instance.update_heartbeat.assert_awaited_once_with(1)


# ---------------------------------------------------------------------------
# test_list_machines_returns_paginated_results
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_list_machines_returns_paginated_results(mock_cache):
    """
    list action must return a dict with 'machines' list and integer 'total'.
    """
    mock_session = MagicMock()

    # Build two minimal machine mocks that satisfy MachineResponse.model_validate
    def _make_machine(mid: int, name: str):
        m = MagicMock()
        m.id = mid
        m.name = name
        m.api_key = f"yp_key{mid}"
        m.is_active = True
        from datetime import datetime
        m.created_at = datetime(2025, 1, 1)
        m.last_seen_at = None
        m.total_videos_uploaded = 0
        m.total_queries_processed = 0
        return m

    fake_machines = [_make_machine(1, "m1"), _make_machine(2, "m2")]

    with patch("app.actions.machines.list.MachinesRepo") as MockRepo:
        mock_repo_instance = AsyncMock()
        mock_repo_instance.list_all.return_value = (fake_machines, 2)
        MockRepo.return_value = mock_repo_instance

        from app.actions.machines import list as list_action

        result = await list_action.execute(
            payload={"limit": 10, "offset": 0},
            session=mock_session,
            cache=mock_cache,
        )

    assert result["total"] == 2
    assert isinstance(result["machines"], list)
    assert len(result["machines"]) == 2
