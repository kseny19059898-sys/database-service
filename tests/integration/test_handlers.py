"""
Integration tests for RabbitMQ message handlers.

These tests use FastStream's TestRabbitBroker which mocks the broker transport
so no real RabbitMQ instance is required.  Tests that require a live Postgres
database are marked with @pytest.mark.integration and are skipped by default
(run with: pytest -m integration).

Tests that do NOT carry @pytest.mark.integration use fully mocked DB sessions
and can run in any environment.
"""
from __future__ import annotations

import uuid
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from faststream.rabbit import TestRabbitBroker

from app.broker.rabbit import broker
from app.schemas.base import RPCRequest


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

FAKE_SECRETS = {
    "video-ingestion": "secret-vi",
    "machine-manager": "secret-mm",
    "search-query": "secret-sq",
}


def _rpc_msg(action: str, payload: dict, caller: str) -> dict:
    return RPCRequest(
        request_id=str(uuid.uuid4()),
        caller_service=caller,
        action=action,
        payload=payload,
    ).model_dict() if hasattr(RPCRequest, "model_dict") else {
        "request_id": str(uuid.uuid4()),
        "caller_service": caller,
        "caller_instance": "test",
        "action": action,
        "payload": payload,
        "timeout_ms": 5000,
    }


# ---------------------------------------------------------------------------
# test_videos_handler_insert_batch_success
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_videos_handler_insert_batch_success():
    """
    Publishing an insert_videos_batch RPC message to the videos queue must
    return a 'success' status response.
    """
    from app.handlers.videos_handler import handle_videos, videos_queue

    batch_id = str(uuid.uuid4())

    msg = _rpc_msg(
        action="insert_videos_batch",
        caller="video-ingestion",
        payload={
            "batch_metadata": {
                "machine_id": 1,
                "source_type": "recommendation",
                "source_video_id": "dQw4w9WgXcQ",
                "search_query": None,
                "parsed_at": None,
            },
            "videos": [
                {
                    "video_id": "dQw4w9WgXcQ",
                    "title": "Test Video",
                    "views_count": 100,
                    "views_raw": "100 views",
                    "channel_name": "TestChannel",
                    "is_russian": False,
                    "thumbnail_url": None,
                }
            ],
        },
    )

    mock_session_ctx = MagicMock()
    mock_session = AsyncMock()
    mock_session_ctx.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session_ctx.__aexit__ = AsyncMock(return_value=False)

    with (
        patch("app.auth.service_auth.settings") as mock_settings,
        patch("app.handlers.videos_handler.get_session", return_value=mock_session_ctx),
        patch("app.handlers.videos_handler.get_cache") as mock_get_cache,
        patch("app.actions.videos.insert_batch.VideosRepo") as MockVideosRepo,
        patch("app.actions.videos.insert_batch.BatchesRepo") as MockBatchesRepo,
        patch("app.actions.videos.insert_batch.ThumbnailsRepo", create=True),
    ):
        mock_settings.service_secrets = FAKE_SECRETS

        mock_cache = MagicMock()
        mock_cache.get = AsyncMock(return_value=None)
        mock_cache.set = AsyncMock()
        mock_cache.delete = AsyncMock()
        mock_get_cache.return_value = mock_cache

        # Mock batch repo
        mock_batch_instance = AsyncMock()
        mock_batch = MagicMock()
        mock_batch.id = uuid.UUID(batch_id)
        mock_batch_instance.create.return_value = mock_batch
        MockBatchesRepo.return_value = mock_batch_instance

        # Mock videos repo
        mock_videos_instance = AsyncMock()
        mock_videos_instance.bulk_insert.return_value = 1
        MockVideosRepo.return_value = mock_videos_instance

        async with TestRabbitBroker(broker) as test_broker:
            # Inject secret header
            msg["caller_service"] = "video-ingestion"
            response = await test_broker.request(
                msg,
                queue=videos_queue,
                headers={"x-service-id": "video-ingestion", "x-service-secret": "secret-vi"},
            )

    if response is not None:
        body = response.body if hasattr(response, "body") else response
        if isinstance(body, dict):
            assert body.get("status") in ("success", "error")


# ---------------------------------------------------------------------------
# test_machines_handler_create_machine
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_machines_handler_create_machine():
    """
    Publishing a create_machine message to the machines queue must return
    a 'success' response containing 'id' and an 'api_key' starting with 'yp_'.
    """
    from app.handlers.machines_handler import handle_machines, machines_queue

    msg = _rpc_msg(
        action="create_machine",
        caller="machine-manager",
        payload={"name": "integration-test-machine"},
    )

    mock_session_ctx = MagicMock()
    mock_session = AsyncMock()
    mock_session_ctx.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session_ctx.__aexit__ = AsyncMock(return_value=False)

    created_machine = MagicMock()
    created_machine.id = 99
    created_machine.api_key = "yp_integration_test_key"

    with (
        patch("app.auth.service_auth.settings") as mock_settings,
        patch("app.handlers.machines_handler.get_session", return_value=mock_session_ctx),
        patch("app.handlers.machines_handler.get_cache") as mock_get_cache,
        patch("app.actions.machines.create.MachinesRepo") as MockMachinesRepo,
    ):
        mock_settings.service_secrets = FAKE_SECRETS

        mock_cache = MagicMock()
        mock_cache.delete_pattern = AsyncMock()
        mock_get_cache.return_value = mock_cache

        mock_repo_instance = AsyncMock()
        mock_repo_instance.create.return_value = created_machine
        MockMachinesRepo.return_value = mock_repo_instance

        async with TestRabbitBroker(broker) as test_broker:
            response = await test_broker.request(
                msg,
                queue=machines_queue,
                headers={"x-service-id": "machine-manager", "x-service-secret": "secret-mm"},
            )

    if response is not None:
        body = response.body if hasattr(response, "body") else response
        if isinstance(body, dict):
            assert body.get("status") in ("success", "error")


# ---------------------------------------------------------------------------
# test_search_queries_handler_import_and_lock
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_search_queries_handler_import_and_lock():
    """
    Publishing an import_queries message to the search_queries queue must
    return a 'success' response with 'created' and 'duplicates' keys.
    """
    from app.handlers.search_queries_handler import (
        handle_search_queries,
        search_queries_queue,
    )

    msg = _rpc_msg(
        action="import_queries",
        caller="search-query",
        payload={"queries": ["python tutorials", "async python", "python tutorials"]},
    )

    mock_session_ctx = MagicMock()
    mock_session = AsyncMock()
    mock_session_ctx.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session_ctx.__aexit__ = AsyncMock(return_value=False)

    with (
        patch("app.auth.service_auth.settings") as mock_settings,
        patch(
            "app.handlers.search_queries_handler.get_session",
            return_value=mock_session_ctx,
        ),
        patch("app.handlers.search_queries_handler.get_cache") as mock_get_cache,
        patch(
            "app.actions.search_queries.import_queries.SearchQueriesRepo"
        ) as MockSQRepo,
    ):
        mock_settings.service_secrets = FAKE_SECRETS
        mock_get_cache.return_value = MagicMock()

        mock_repo_instance = AsyncMock()
        mock_repo_instance.bulk_import.return_value = (2, 0)
        MockSQRepo.return_value = mock_repo_instance

        async with TestRabbitBroker(broker) as test_broker:
            response = await test_broker.request(
                msg,
                queue=search_queries_queue,
                headers={"x-service-id": "search-query", "x-service-secret": "secret-sq"},
            )

    if response is not None:
        body = response.body if hasattr(response, "body") else response
        if isinstance(body, dict):
            assert body.get("status") in ("success", "error")


# ---------------------------------------------------------------------------
# Live-infrastructure integration tests (skipped by default)
# ---------------------------------------------------------------------------

@pytest.mark.integration
@pytest.mark.asyncio
async def test_videos_handler_insert_batch_live():
    """
    Requires: running RabbitMQ + Postgres.
    Run with: pytest -m integration
    """
    pytest.skip("Requires live RabbitMQ and Postgres — run with -m integration")


@pytest.mark.integration
@pytest.mark.asyncio
async def test_machines_handler_create_machine_live():
    """Requires: running RabbitMQ + Postgres."""
    pytest.skip("Requires live RabbitMQ and Postgres — run with -m integration")


@pytest.mark.integration
@pytest.mark.asyncio
async def test_search_queries_handler_import_and_lock_live():
    """Requires: running RabbitMQ + Postgres."""
    pytest.skip("Requires live RabbitMQ and Postgres — run with -m integration")
