class DomainError(Exception):
    """Base exception for domain-level errors."""


class InvalidAgentError(DomainError):
    """Raised when an agent violates domain invariants."""


class InvalidAgentVersionError(DomainError):
    """Raised when an agent version is invalid."""


class InvalidExecutionTransitionError(DomainError):
    """Raised when an execution transition is not allowed."""
