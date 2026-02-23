"""Custom domain exceptions.

These provide meaningful error types that the error handlers
translate into appropriate HTTP responses. Using domain-specific
exceptions keeps business logic expressive and decoupled from HTTP.
"""


class AppError(Exception):
    """Base application error."""

    def __init__(self, message: str, status_code: int = 500):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class ValidationError(AppError):
    """Raised when input data fails validation rules."""

    def __init__(self, message: str, errors: dict | None = None):
        super().__init__(message, status_code=400)
        self.errors = errors or {}


class NotFoundError(AppError):
    """Raised when a requested resource does not exist."""

    def __init__(self, resource: str, resource_id: int | str):
        message = f"{resource} with id '{resource_id}' not found"
        super().__init__(message, status_code=404)
        self.resource = resource
        self.resource_id = resource_id


class ConflictError(AppError):
    """Raised when an operation conflicts with existing state."""

    def __init__(self, message: str):
        super().__init__(message, status_code=409)
