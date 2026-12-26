class AgentExecutionError(Exception):
    """Base exception for agent execution failures."""


class AgentEntrypointError(AgentExecutionError):
    """Raised when an agent entrypoint is invalid or unavailable."""


class AgentOutputError(AgentExecutionError):
    """Raised when an agent returns invalid output."""


class AgentProcessError(AgentExecutionError):
    """Raised when the agent process fails."""
