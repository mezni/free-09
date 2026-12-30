import anyio
import pytest
from mcp.server.mcpserver.exceptions import ToolError


def call_tool(server, name: str, arguments: dict):
    return anyio.run(server.call_tool, name, arguments)


def test_alice_only_discovers_app_agents(mcp_environment):
    server = mcp_environment.server("local|alice")

    result = call_tool(server, "list_agents", {})

    agents = result.structured_content["result"]

    assert [agent["slug"] for agent in agents] == ["app-code-review"]


def test_charlie_only_discovers_bi_agents(mcp_environment):
    server = mcp_environment.server("local|charlie")

    result = call_tool(server, "list_agents", {})

    agents = result.structured_content["result"]

    assert [agent["slug"] for agent in agents] == ["bi-data-quality"]


def test_bob_can_discover_app_agents(mcp_environment):
    server = mcp_environment.server("local|bob")

    result = call_tool(server, "list_agents", {})

    assert len(result.structured_content["result"]) == 1
    assert result.structured_content["result"][0]["slug"] == "app-code-review"


def test_diana_can_discover_agents_from_both_teams(mcp_environment):
    server = mcp_environment.server("local|diana")

    result = call_tool(server, "list_agents", {})

    slugs = {agent["slug"] for agent in result.structured_content["result"]}

    assert slugs == {"app-code-review", "bi-data-quality"}


@pytest.mark.parametrize(
    ("subject", "unauthorized_team"),
    [
        ("local|alice", "bi"),
        ("local|charlie", "app"),
    ],
)
def test_explicit_unauthorized_team_is_rejected(
    mcp_environment,
    subject,
    unauthorized_team,
):
    server = mcp_environment.server(subject)
    team_id = (
        mcp_environment.bi_agent.team_id
        if unauthorized_team == "bi"
        else mcp_environment.app_agent.team_id
    )

    with pytest.raises(ToolError, match="access denied"):
        call_tool(
            server,
            "list_agents",
            {"team_id": str(team_id)},
        )


def test_alice_cannot_get_bi_agent(mcp_environment):
    server = mcp_environment.server("local|alice")

    with pytest.raises(ToolError, match="access denied"):
        call_tool(
            server,
            "get_agent",
            {"agent_id": str(mcp_environment.bi_agent.id)},
        )


def test_charlie_cannot_get_app_agent(mcp_environment):
    server = mcp_environment.server("local|charlie")

    with pytest.raises(ToolError, match="access denied"):
        call_tool(
            server,
            "get_agent",
            {"agent_id": str(mcp_environment.app_agent.id)},
        )
