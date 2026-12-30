from copilot import SessionEventType
from copilot.session import SessionEvent

from agent_platform.infrastructure.copilot.exceptions import (
    CopilotResponseError,
)


def extract_assistant_response(event: SessionEvent | None) -> str:
    """Extract the final assistant response from a Copilot session event."""

    if event is None:
        raise CopilotResponseError("Copilot did not return a session event.")

    if event.type != SessionEventType.ASSISTANT_MESSAGE:
        raise CopilotResponseError(
            f"Expected assistant.message, received {event.type.value}."
        )

    content = getattr(event.data, "content", None)

    if not isinstance(content, str) or not content.strip():
        raise CopilotResponseError("Copilot returned an empty assistant response.")

    return content.strip()
