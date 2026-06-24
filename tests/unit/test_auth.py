"""
Unit tests for service authentication and permission checks.
"""
from __future__ import annotations

from unittest.mock import patch

import pytest

from app.auth.permissions import is_action_allowed
from app.auth.service_auth import verify_service
from app.core.exceptions import AuthenticationError, ForbiddenError


# ---------------------------------------------------------------------------
# Helper: patch settings.service_secrets with known test values
# ---------------------------------------------------------------------------

FAKE_SECRETS = {
    "video-ingestion": "secret-vi",
    "machine-manager": "secret-mm",
    "search-query": "secret-sq",
}


# ---------------------------------------------------------------------------
# test_valid_service_secret_passes
# ---------------------------------------------------------------------------

def test_valid_service_secret_passes():
    """
    verify_service must not raise when the correct secret and an allowed
    action are supplied.
    """
    with patch("app.auth.service_auth.settings") as mock_settings:
        mock_settings.service_secrets = FAKE_SECRETS
        # Should complete without raising
        verify_service("video-ingestion", "secret-vi", "insert_videos_batch")


# ---------------------------------------------------------------------------
# test_invalid_secret_raises_authentication_error
# ---------------------------------------------------------------------------

def test_invalid_secret_raises_authentication_error():
    """A wrong secret must raise AuthenticationError."""
    with patch("app.auth.service_auth.settings") as mock_settings:
        mock_settings.service_secrets = FAKE_SECRETS
        with pytest.raises(AuthenticationError):
            verify_service("video-ingestion", "wrong-secret", "insert_videos_batch")


# ---------------------------------------------------------------------------
# test_forbidden_action_raises_forbidden_error
# ---------------------------------------------------------------------------

def test_forbidden_action_raises_forbidden_error():
    """
    A valid secret but an action not in the service's permission set must
    raise ForbiddenError.
    """
    with patch("app.auth.service_auth.settings") as mock_settings:
        mock_settings.service_secrets = FAKE_SECRETS
        with pytest.raises(ForbiddenError):
            # video-ingestion is not allowed to call import_queries
            verify_service("video-ingestion", "secret-vi", "import_queries")


# ---------------------------------------------------------------------------
# test_video_ingestion_can_call_insert_videos_batch
# ---------------------------------------------------------------------------

def test_video_ingestion_can_call_insert_videos_batch():
    """video-ingestion service must be allowed to call insert_videos_batch."""
    assert is_action_allowed("video-ingestion", "insert_videos_batch") is True


# ---------------------------------------------------------------------------
# test_machine_manager_cannot_call_import_queries
# ---------------------------------------------------------------------------

def test_machine_manager_cannot_call_import_queries():
    """machine-manager must NOT be allowed to call import_queries."""
    assert is_action_allowed("machine-manager", "import_queries") is False
