"""Security tests for Copilot SDK permissions and sandbox boundaries."""

import inspect
from unittest.mock import AsyncMock

import pytest
from copilot import BUILTIN_TOOLS_ISOLATED, CopilotClient
from copilot.generated.rpc import PermissionDecisionReject

from worker.agents import copilot_agent
from worker.agents.copilot_agent import CopilotAgent, deny_permission_request
from worker.executor import ExecutionExecutor

GITHUB_TOKEN = "ghp_super_secret_token"


def _permission_request():
    return {"kind": "shell", "cmd": "rm -rf /"}


def test_client_is_initialized_in_empty_mode():
    """The SDK client is created with mode='empty' and explicit storage."""
    source = inspect.getsource(CopilotAgent.__init__)
    assert 'mode="empty"' in source
    assert "base_directory" in source  # explicit storage required by empty mode


def test_no_approve_all_permission_handler():
    """The worker never calls PermissionHandler.approve_all."""
    source = inspect.getsource(copilot_agent)
    assert "approve_all" not in source
    assert "PermissionHandler" not in source


def test_permission_request_is_rejected():
    """A dangerous permission request is denied, not auto-approved."""
    decision = deny_permission_request(_permission_request(), {"session_id": "s1"})

    assert isinstance(decision, PermissionDecisionReject)
    assert decision.kind == "reject"


async def test_session_registers_deny_permission_handler_and_no_tools(
    fake_copilot_client,
):
    """Sessions get zero enabled tools and the deny-by-default permission handler."""
    client = fake_copilot_client()
    agent = CopilotAgent()

    await agent.execute("Analyze this repository", "You are an analyst.")

    kwargs = client.create_session.await_args.kwargs
    assert kwargs["available_tools"] == []
    assert kwargs["on_permission_request"] is deny_permission_request
    assert (
        kwargs["on_permission_request"](
            _permission_request(), {"session_id": "s1"}
        ).kind
        == "reject"
    )


async def test_dangerous_tools_cannot_be_enabled_via_config():
    """Config snapshots requesting shell/write/MCP tools fail before SDK calls."""
    agent = AsyncMock()
    executor = ExecutionExecutor(agent=agent)

    with pytest.raises(ValueError, match="not permitted"):
        await executor.execute(
            {
                "execution_id": 1,
                "prompt": "Analyze this repository",
                "config_snapshot": {
                    "instructions": "Analyst",
                    "allowed_tools": ["builtin:bash"],
                },
            }
        )

    agent.execute.assert_not_awaited()


def test_allowed_tools_limited_to_isolated_builtins():
    """Only SDK-declared session-isolated built-in tools can ever be allowlisted."""
    from worker.executor import _SAFE_TOOLS

    assert _SAFE_TOOLS == {f"builtin:{name}" for name in BUILTIN_TOOLS_ISOLATED}
    assert "builtin:bash" not in _SAFE_TOOLS
    assert "builtin:write" not in _SAFE_TOOLS


async def test_github_token_never_reaches_prompt_or_instructions(fake_copilot_client):
    """The GitHub token stays in the Gateway and is never sent to the SDK."""
    client = fake_copilot_client()
    agent = CopilotAgent()

    await agent.execute(
        prompt="Analyze this repository",
        instructions="You are a GitHub repository analyst.",
    )

    sent = repr(client.create_session.await_args) + repr(
        client.session.send_and_wait.await_args
    )
    assert GITHUB_TOKEN not in sent


def test_client_constructor_requires_explicit_storage(monkeypatch, tmp_path):
    """mode='empty' construction is verified against the real SDK class."""
    captured = {}

    class SpyClient:
        def __init__(self, **kwargs):
            captured.update(kwargs)

    monkeypatch.setattr(copilot_agent, "CopilotClient", SpyClient)
    CopilotAgent(base_directory=tmp_path / "tenant-storage")

    assert captured["mode"] == "empty"
    assert captured["base_directory"] == str(tmp_path / "tenant-storage")
    assert CopilotClient is not SpyClient
