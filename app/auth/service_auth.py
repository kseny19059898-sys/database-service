from app.config import settings
from app.auth.permissions import is_action_allowed
from app.core.exceptions import AuthenticationError, ForbiddenError


def verify_service(service_id: str, service_secret: str, action: str) -> None:
    """Verify service identity and permissions. Raises on failure."""
    expected_secret = settings.service_secrets.get(service_id)
    if not expected_secret or expected_secret != service_secret:
        raise AuthenticationError(f"Invalid credentials for service: {service_id}")
    if not is_action_allowed(service_id, action):
        raise ForbiddenError(f"Service {service_id} is not allowed to call action: {action}")
