"""Integration tests for CopilotAgent against a fake Copilot SDK client/session."""

import pytest
from copilot import CopilotClient

from worker.agents.copilot_agent import CopilotAgent


async def test_client_starts_and_stops(fake_copilot_client):
    """The Copilot client lifecycle is started and stopped by the agent."""
    client = fake_copilot_client()
    agent = CopilotAgent()

    await agent.start()
    await agent.stop()

    client.start.assert_awaited_once()
    client.stop.assert_awaited_once()


async def test_session_created_with_instructions_and_prompt(fake_copilot_client):
    """A session is created with instructions/model and receives the prompt."""
    client = fake_copilot_client(content="Repository analysis ready")
    agent = CopilotAgent()

    await agent.start()
    result = await agent.execute(
        prompt="Analyze this repository",
        instructions="You are a GitHub repository analyst.",
        model="auto",
    )
    await agent.stop()

    assert result == "Repository analysis ready"
    client.create_session.assert_awaited_once()
    kwargs = client.create_session.await_args.kwargs
    assert kwargs["model"] == "auto"
    assert kwargs["system_message"] == {
        "content": "You are a GitHub repository analyst."
    }
    assert kwargs["available_tools"] == []
    assert kwargs["on_permission_request"] is not None
    client.session.send_and_wait.assert_awaited_once_with("Analyze this repository")
    client.session.disconnect.assert_awaited_once()


async def test_response_is_retrieved_from_session_data(fake_copilot_client):
    """The agent returns response.data.content from the SDK event."""
    client = fake_copilot_client(content="3 findings")
    agent = CopilotAgent()

    assert await agent.execute("prompt", "instructions") == "3 findings"
    assert client.session.disconnect.await_count == 1


async def test_empty_response_raises_and_disconnects(fake_copilot_client):
    """An empty SDK response raises RuntimeError and still closes the session."""
    client = fake_copilot_client(content="")
    agent = CopilotAgent()

    with pytest.raises(RuntimeError, match="Empty Copilot response"):
        await agent.execute("prompt", "instructions")

    client.session.disconnect.assert_awaited_once()


async def test_sdk_create_session_error_propagates(fake_copilot_client):
    """Errors raised while creating the session propagate to the caller."""
    fake_copilot_client(error=RuntimeError("SDK unavailable"))
    agent = CopilotAgent()

    with pytest.raises(RuntimeError, match="SDK unavailable"):
        await agent.execute("prompt", "instructions")


async def test_sdk_send_error_propagates_and_disconnects(fake_copilot_client):
    """Errors raised while sending the prompt propagate and close the session."""
    client = fake_copilot_client()
    client.session.send_and_wait.side_effect = TimeoutError("SDK timed out")
    agent = CopilotAgent()

    with pytest.raises(TimeoutError, match="SDK timed out"):
        await agent.execute("prompt", "instructions")

    client.session.disconnect.assert_awaited_once()


def test_default_constructor_uses_copilot_client_class(monkeypatch):
    """CopilotAgent wires the real CopilotClient class by default."""
    from worker.agents import copilot_agent

    captured = {}
    real_client = CopilotClient

    class SpyClient:
        def __init__(self, **kwargs):
            captured.update(kwargs)

    monkeypatch.setattr(copilot_agent, "CopilotClient", SpyClient)

    copilot_agent.CopilotAgent()
    assert real_client is CopilotClient
    assert captured["mode"] == "empty"
    assert captured["base_directory"]
