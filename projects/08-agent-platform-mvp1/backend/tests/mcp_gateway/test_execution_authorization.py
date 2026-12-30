import anyio
import pytest
from mcp.server.mcpserver.exceptions import ToolError

from agent_platform.application.executions.commands import (
    CreateExecutionCommand,
)


def call_tool(server, name: str, arguments: dict):
    return anyio.run(server.call_tool, name, arguments)


def test_alice_can_invoke_app_agent(mcp_environment):
    server = mcp_environment.server("local|alice")

    result = call_tool(
        server,
        "invoke_agent",
        {
            "agent_id": str(mcp_environment.app_agent.id),
            "agent_version_id": str(mcp_environment.app_version.id),
            "task": "Review the insurance contracts API.",
        },
    )

    assert result.is_error is False


def test_charlie_can_invoke_bi_agent(mcp_environment):
    server = mcp_environment.server("local|charlie")

    result = call_tool(
        server,
        "invoke_agent",
        {
            "agent_id": str(mcp_environment.bi_agent.id),
            "agent_version_id": str(mcp_environment.bi_version.id),
            "task": "Analyze the quality of insurance data.",
        },
    )

    assert result.is_error is False


def test_bob_cannot_invoke_app_agent(mcp_environment):
    server = mcp_environment.server("local|bob")

    with pytest.raises(ToolError, match="not found,? or access denied"):
        call_tool(
            server,
            "invoke_agent",
            {
                "agent_id": str(mcp_environment.app_agent.id),
                "agent_version_id": str(mcp_environment.app_version.id),
                "task": "Review the insurance contracts API.",
            },
        )


def test_alice_cannot_invoke_bi_agent(mcp_environment):
    server = mcp_environment.server("local|alice")

    with pytest.raises(ToolError, match="not found,? or access denied"):
        call_tool(
            server,
            "invoke_agent",
            {
                "agent_id": str(mcp_environment.bi_agent.id),
                "agent_version_id": str(mcp_environment.bi_version.id),
                "task": "Analyze BI data.",
            },
        )


def test_charlie_cannot_retrieve_app_execution(mcp_environment):
    alice = mcp_environment.actor("local|alice")

    execution = mcp_environment.execution_service.create(
        alice,
        CreateExecutionCommand(
            agent_id=mcp_environment.app_agent.id,
            agent_version_id=mcp_environment.app_version.id,
            task="Review application code.",
        ),
    )

    server = mcp_environment.server("local|charlie")

    with pytest.raises(ToolError, match="not found,? or access denied"):
        call_tool(
            server,
            "get_execution",
            {"execution_id": str(execution.id)},
        )


def test_alice_can_retrieve_her_team_execution(mcp_environment):
    alice = mcp_environment.actor("local|alice")

    execution = mcp_environment.execution_service.create(
        alice,
        CreateExecutionCommand(
            agent_id=mcp_environment.app_agent.id,
            agent_version_id=mcp_environment.app_version.id,
            task="Review application code.",
        ),
    )

    server = mcp_environment.server("local|alice")

    result = call_tool(
        server,
        "get_execution",
        {"execution_id": str(execution.id)},
    )

    assert result.is_error is False
