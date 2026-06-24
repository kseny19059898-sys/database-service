class DatabaseServiceError(Exception):
    """Base exception for all Database Service errors."""

    code: str = "DATABASE_SERVICE_ERROR"

    def __init__(self, message: str, code: str | None = None) -> None:
        self.message = message
        if code is not None:
            self.code = code
        super().__init__(message)

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(code={self.code!r}, message={self.message!r})"


class ValidationError(DatabaseServiceError):
    code = "VALIDATION_ERROR"

    def __init__(self, message: str = "Validation failed") -> None:
        super().__init__(message)


class NotFoundError(DatabaseServiceError):
    code = "NOT_FOUND"

    def __init__(self, message: str = "Resource not found") -> None:
        super().__init__(message)


class ForbiddenError(DatabaseServiceError):
    code = "FORBIDDEN"

    def __init__(self, message: str = "Access forbidden") -> None:
        super().__init__(message)


class DatabaseUnavailableError(DatabaseServiceError):
    code = "DB_UNAVAILABLE"

    def __init__(self, message: str = "Database is unavailable") -> None:
        super().__init__(message)


class ServiceDegradedError(DatabaseServiceError):
    code = "SERVICE_DEGRADED"

    def __init__(self, message: str = "Service is degraded") -> None:
        super().__init__(message)


class ActionNotFoundError(DatabaseServiceError):
    code = "ACTION_NOT_FOUND"

    def __init__(self, message: str = "Action not found") -> None:
        super().__init__(message)


class AuthenticationError(DatabaseServiceError):
    code = "AUTHENTICATION_ERROR"

    def __init__(self, message: str = "Authentication failed") -> None:
        super().__init__(message)
