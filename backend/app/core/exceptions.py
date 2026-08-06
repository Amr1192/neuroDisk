from typing import Any, Optional


class NeuraDeskException(Exception):
    def __init__(
        self,
        message: str,
        code: str = "INTERNAL_ERROR",
        status_code: int = 500,
        details: Optional[list[Any]] = None,
    ):
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or []
        super().__init__(message)


class NotFoundError(NeuraDeskException):
    def __init__(self, resource: str = "Resource"):
        super().__init__(f"{resource} not found", "NOT_FOUND", 404)


class UnauthorizedError(NeuraDeskException):
    def __init__(self, message: str = "Unauthorized"):
        super().__init__(message, "UNAUTHORIZED", 401)


class ForbiddenError(NeuraDeskException):
    def __init__(self, message: str = "Forbidden"):
        super().__init__(message, "FORBIDDEN", 403)


class ValidationError(NeuraDeskException):
    def __init__(self, message: str, details: Optional[list[Any]] = None):
        super().__init__(message, "VALIDATION_ERROR", 422, details)


class ConflictError(NeuraDeskException):
    def __init__(self, message: str):
        super().__init__(message, "CONFLICT", 409)


class RateLimitError(NeuraDeskException):
    def __init__(self, message: str = "Rate limit exceeded"):
        super().__init__(message, "RATE_LIMIT", 429)


class StorageQuotaError(NeuraDeskException):
    def __init__(self, message: str = "Storage quota exceeded"):
        super().__init__(message, "STORAGE_QUOTA", 413)
