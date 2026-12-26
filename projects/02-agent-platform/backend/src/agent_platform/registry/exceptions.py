class RegistryError(Exception):
    """Base exception for agent registry errors."""


class AgentNotFoundError(RegistryError):
    """Raised when an agent cannot be found."""


class DuplicateAgentError(RegistryError):
    """Raised when an agent version is already registered."""


class InvalidAgentManifestError(RegistryError):
    """Raised when an agent YAML manifest is invalid."""
