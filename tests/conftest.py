"""
Shared pytest fixtures for the Database Service test suite.
"""
from __future__ import annotations

import uuid
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from app.cache.redis_client import CacheManager
from app.database.base import Base


# ---------------------------------------------------------------------------
# Async SQLite session (in-memory, no external deps required)
# ---------------------------------------------------------------------------

@pytest.fixture
async def async_session():
    """
    Provide a fresh SQLAlchemy AsyncSession backed by an in-memory SQLite
    database.  Each test gets its own engine so state never bleeds across.

    NOTE: The production schema uses PostgreSQL-specific constructs (schemas,
    UUID columns, etc.).  For unit tests the session is usually replaced by
    AsyncMock; this fixture is intended for lightweight repository integration
    tests that only need a real session object, not the full PG schema.
    """
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False,
    )
    async with engine.begin() as conn:
        # Only create tables that are dialect-agnostic (Base subclasses that
        # don't use PG-specific types).  In practice, unit tests mock the repo
        # layer so the schema is rarely needed.
        try:
            await conn.run_sync(Base.metadata.create_all)
        except Exception:
            # PG-specific columns (UUID, schemas) will fail on SQLite — that
            # is expected; tests that need a real session must handle this.
            pass

    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as session:
        yield session

    await engine.dispose()


# ---------------------------------------------------------------------------
# Cache fixture
# ---------------------------------------------------------------------------

@pytest.fixture
def mock_cache():
    """Return a CacheManager with redis=None (all ops are no-ops)."""
    return CacheManager(redis=None)


# ---------------------------------------------------------------------------
# Domain object fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def sample_machine():
    """Return a minimal Machine-like object (plain namespace, no DB required)."""
    machine = MagicMock()
    machine.id = 1
    machine.name = "test-machine-01"
    machine.api_key = "yp_abc123testkey"
    machine.is_active = True
    machine.created_at = datetime(2025, 1, 1, 12, 0, 0)
    machine.last_seen_at = None
    machine.total_videos_uploaded = 0
    machine.total_queries_processed = 0
    return machine


@pytest.fixture
def sample_video_data():
    """Return a dict that matches VideoData / InsertBatchRequest.videos schema."""
    return {
        "video_id": "dQw4w9WgXcQ",
        "title": "Sample Video Title",
        "views_count": 1_000_000,
        "views_raw": "1M views",
        "channel_name": "SampleChannel",
        "is_russian": False,
        "thumbnail_url": "https://i.ytimg.com/vi/dQw4w9WgXcQ/hqdefault.jpg",
    }


@pytest.fixture
def sample_batch_metadata():
    """Return a dict that matches BatchMetadata schema."""
    return {
        "machine_id": 1,
        "source_type": "recommendation",
        "source_video_id": "dQw4w9WgXcQ",
        "search_query": None,
        "parsed_at": datetime(2025, 6, 1, 10, 0, 0).isoformat(),
    }
