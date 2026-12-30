class AuthorizationError(Exception):
    """Base authorization exception."""


class AccessDeniedError(AuthorizationError):
    """Raised when an actor is not authorized to perform an operation."""
