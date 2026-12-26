class DomainError(Exception):
    """Base exception for domain rule violations."""


class InvalidAgentDefinitionError(DomainError):
    """Raised when an agent definition is invalid."""


class InvalidExecutionTransitionError(DomainError):
    """Raised when an execution makes an invalid state transition."""


class InvalidAgentResultError(DomainError):
    """Raised when an agent returns an invalid result."""
