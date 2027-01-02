"""Unit tests for the execution payload contract and ExecutionExecutor."""

from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from worker.consumer import build_execution_payload
from worker.executor import ExecutionExecutor, validate_allowed_tools


def _agent_stub():
    return SimpleNamespace(
        execute=AsyncMock(return_value="Analyzer output"),
        start=AsyncMock(),
        stop=AsyncMock(),
    )


def test_build_execution_payload_matches_sdk_contract():
    """The worker passes execution_id, prompt and config_snapshot to the SDK."""
    execution = SimpleNamespace(
        id=1,
        prompt="Analyze this repository",
        config_snapshot={
            "instructions": "You are a GitHub repository analyst.",
            "model": "auto",
            "allowed_tools": [],
        },
    )

    assert build_execution_payload(execution) == {
        "execution_id": 1,
        "prompt": "Analyze this repository",
        "config_snapshot": {
            "instructions": "You are a GitHub repository analyst.",
            "model": "auto",
            "allowed_tools": [],
        },
    }


async def test_executor_forwards_instructions_prompt_model_and_tools():
    """ExecutionExecutor maps the execution payload onto CopilotAgent.execute."""
    agent = _agent_stub()
    executor = ExecutionExecutor(agent=agent)

    result = await executor.execute(
        {
            "execution_id": 1,
            "prompt": "Analyze this repository",
            "config_snapshot": {
                "instructions": "You are a GitHub repository analyst.",
                "model": "gpt-5",
                "allowed_tools": [],
            },
        }
    )

    assert result == "Analyzer output"
    agent.execute.assert_awaited_once_with(
        prompt="Analyze this repository",
        instructions="You are a GitHub repository analyst.",
        model="gpt-5",
        allowed_tools=[],
    )


async def test_executor_defaults_model_and_allowed_tools():
    """Missing optional config keys default to model='auto' and no tools."""
    agent = _agent_stub()
    executor = ExecutionExecutor(agent=agent)

    await executor.execute(
        {
            "execution_id": 2,
            "prompt": "Summarize",
            "config_snapshot": {"instructions": "Be concise."},
        }
    )

    agent.execute.assert_awaited_once_with(
        prompt="Summarize",
        instructions="Be concise.",
        model="auto",
        allowed_tools=[],
    )


async def test_executor_requires_instructions():
    """An execution without instructions fails before calling the SDK."""
    agent = _agent_stub()
    executor = ExecutionExecutor(agent=agent)

    with pytest.raises(KeyError):
        await executor.execute(
            {"execution_id": 3, "prompt": "Summarize", "config_snapshot": {}}
        )

    agent.execute.assert_not_awaited()


async def test_executor_propagates_sdk_error():
    """SDK failures propagate so the consumer can store a failed result."""
    agent = _agent_stub()
    agent.execute.side_effect = RuntimeError("SDK disconnected")
    executor = ExecutionExecutor(agent=agent)

    with pytest.raises(RuntimeError, match="SDK disconnected"):
        await executor.execute(
            {
                "execution_id": 4,
                "prompt": "Analyze",
                "config_snapshot": {"instructions": "Analyst"},
            }
        )


async def test_executor_start_stop_delegate_to_agent():
    agent = _agent_stub()
    executor = ExecutionExecutor(agent=agent)

    await executor.start()
    await executor.stop()

    agent.start.assert_awaited_once()
    agent.stop.assert_awaited_once()


@pytest.mark.parametrize("allowed_tools", [None, []])
def test_validate_allowed_tools_accepts_empty(allowed_tools):
    assert validate_allowed_tools(allowed_tools) == []


def test_validate_allowed_tools_accepts_isolated_builtin_only():
    assert validate_allowed_tools(["builtin:task_complete"]) == [
        "builtin:task_complete"
    ]


@pytest.mark.parametrize(
    "allowed_tools",
    [
        ["builtin:bash"],
        ["builtin:write"],
        ["builtin:*"],
        ["mcp:*"],
        ["*"],
        "builtin:bash",
    ],
)
def test_validate_allowed_tools_rejects_dangerous_or_malformed_entries(allowed_tools):
    with pytest.raises((ValueError, TypeError), match="not permitted|must be a list"):
        validate_allowed_tools(allowed_tools)
