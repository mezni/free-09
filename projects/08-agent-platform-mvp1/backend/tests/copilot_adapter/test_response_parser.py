from datetime import UTC, datetime
from uuid import uuid4

import pytest
from copilot import SessionEventType
from copilot.session import AssistantMessageData, SessionEvent

from agent_platform.infrastructure.copilot.exceptions import (
    CopilotResponseError,
)
from agent_platform.infrastructure.copilot.response_parser import (
    extract_assistant_response,
)


def assistant_event(content: str) -> SessionEvent:
    return SessionEvent(
        id=uuid4(),
        timestamp=datetime.now(UTC),
        type=SessionEventType.ASSISTANT_MESSAGE,
        data=AssistantMessageData(
            content=content,
            message_id="message-001",
        ),
    )


def test_extracts_assistant_response() -> None:
    event = assistant_event("  Execution completed.  ")

    assert extract_assistant_response(event) == "Execution completed."


def test_rejects_empty_response() -> None:
    with pytest.raises(CopilotResponseError):
        extract_assistant_response(assistant_event("   "))


def test_rejects_missing_event() -> None:
    with pytest.raises(CopilotResponseError):
        extract_assistant_response(None)


def test_rejects_non_assistant_event() -> None:
    event = SessionEvent(
        id=uuid4(),
        timestamp=datetime.now(UTC),
        type=SessionEventType.ASSISTANT_TURN_START,
        data=AssistantMessageData(
            content="Not a final response",
            message_id="message-002",
        ),
    )

    with pytest.raises(CopilotResponseError):
        extract_assistant_response(event)
