class DomainError(Exception):
    """Base class for business rule violations."""


class InvalidAgentNameError(DomainError):
    """Raised when an agent name violates domain constraints."""


class InvalidAgentDescriptionError(DomainError):
    """Raised when an agent description violates domain constraints."""


class InvalidAgentTransitionError(DomainError):
    """Raised when an agent lifecycle transition is not allowed."""
