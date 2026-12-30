class AgentDefinitionError(Exception):
    """Base exception for agent definition errors."""


class AgentDefinitionLoadError(AgentDefinitionError):
    """Raised when an agent definition cannot be loaded."""


class AgentDefinitionValidationError(AgentDefinitionError):
    """Raised when an agent definition is invalid."""
