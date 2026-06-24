class DatabaseServiceError(Exception):
    def __init__(self, code: str, message: str, details: dict = None):
        self.code = code
        self.message = message
        self.details = details or {}
        super().__init__(message)

class ValidationError(DatabaseServiceError): pass
class TimeoutError(DatabaseServiceError): pass
class ForbiddenError(DatabaseServiceError): pass
class AuthenticationError(DatabaseServiceError): pass
class ServiceDegradedError(DatabaseServiceError): pass
class NotFoundError(DatabaseServiceError): pass

EXCEPTION_MAP = {
    "VALIDATION_ERROR": ValidationError,
    "FORBIDDEN": ForbiddenError,
    "AUTHENTICATION_ERROR": AuthenticationError,
    "SERVICE_DEGRADED": ServiceDegradedError,
    "NOT_FOUND": NotFoundError,
}

def raise_for_error(code: str, message: str, details: dict = None):
    exc_class = EXCEPTION_MAP.get(code, DatabaseServiceError)
    raise exc_class(code=code, message=message, details=details)
