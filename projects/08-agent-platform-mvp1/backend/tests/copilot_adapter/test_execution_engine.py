from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from copilot import SessionEventType
from copilot.session import AssistantMessageData, SessionEvent

from agent_platform.application.runtime.execution_context import (
    ExecutionContext,
)
from agent_platform.infrastructure.copilot.exceptions import (
    CopilotClientError,
)
from agent_platform.infrastructure.copilot.execution_engine import (
    CopilotExecutionEngine,
)


def make_context() -> ExecutionContext:
    return ExecutionContext(
        execution_id=uuid4(),
        tenant_id=uuid4(),
        team_id=uuid4(),
        agent_id=uuid4(),
        agent_version_id=uuid4(),
        requested_by=uuid4(),
        task="Review the insurance contracts application.",
    )


def make_assistant_event(content: str) -> SessionEvent:
    return SessionEvent(
        id=uuid4(),
        timestamp=datetime.now(UTC),
        type=SessionEventType.ASSISTANT_MESSAGE,
        data=AssistantMessageData(
            content=content,
            message_id="message-001",
        ),
    )


def make_engine():
    client = MagicMock()
    client.start = AsyncMock()
    client.stop = AsyncMock()

    session = MagicMock()
    session.send_and_wait = AsyncMock(
        return_value=make_assistant_event("Review completed.")
    )
    session.disconnect = AsyncMock()

    client.create_session = AsyncMock(return_value=session)

    factory = MagicMock()
    factory.create.return_value = client

    engine = CopilotExecutionEngine(
        client_factory=factory,
        timeout_seconds=30,
    )

    return engine, factory, client, session


def test_executes_task_using_copilot():
    engine, factory, client, session = make_engine()
    context = make_context()

    result = engine.execute(context)

    assert result.output == "Review completed."

    factory.create.assert_called_once_with()
    client.start.assert_awaited_once_with()
    client.create_session.assert_awaited_once_with()

    session.send_and_wait.assert_awaited_once()
    prompt = session.send_and_wait.await_args.args[0]

    assert context.task in prompt
    assert str(context.execution_id) in prompt
    assert session.send_and_wait.await_args.kwargs["timeout"] == 30

    session.disconnect.assert_awaited_once_with()
    client.stop.assert_awaited_once_with()


def test_disconnects_and_stops_client_when_execution_fails():
    engine, _, client, session = make_engine()

    session.send_and_wait.side_effect = RuntimeError("SDK failure")

    with pytest.raises(CopilotClientError):
        engine.execute(make_context())

    session.disconnect.assert_awaited_once_with()
    client.stop.assert_awaited_once_with()


def test_stops_client_when_session_creation_fails():
    engine, _, client, _ = make_engine()

    client.create_session.side_effect = RuntimeError("Session creation failed")

    with pytest.raises(CopilotClientError):
        engine.execute(make_context())

    client.stop.assert_awaited_once_with()


def test_rejects_invalid_timeout():
    with pytest.raises(ValueError):
        CopilotExecutionEngine(timeout_seconds=0)
