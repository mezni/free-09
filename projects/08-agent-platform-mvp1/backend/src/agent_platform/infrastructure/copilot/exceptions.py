class CopilotExecutionError(Exception):
    """Base exception for Copilot execution failures."""


class CopilotResponseError(CopilotExecutionError):
    """Raised when Copilot returns no usable assistant response."""


class CopilotClientError(CopilotExecutionError):
    """Raised when the Copilot client fails."""
