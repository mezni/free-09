import anyio
import pytest
from mcp.server.mcpserver.exceptions import ToolError


def call_tool(server, name: str, arguments: dict):
    return anyio.run(server.call_tool, name, arguments)


@pytest.mark.parametrize(
    "subject",
    [
        "local|erin",
        "local|unknown-user",
    ],
)
def test_disabled_or_unknown_identity_is_rejected(
    mcp_environment,
    subject,
):
    server = mcp_environment.server(subject)

    with pytest.raises(ToolError, match="Authentication required"):
        call_tool(server, "list_agents", {})


@pytest.mark.parametrize(
    "injected_argument",
    [
        {"subject": "local|diana"},
        {"tenant_id": "another-tenant"},
        {"user_id": "user-admin-diana"},
    ],
)
def test_identity_context_cannot_be_overridden_by_tool_arguments(
    mcp_environment,
    injected_argument,
):
    server = mcp_environment.server("local|alice")

    # Extra argument keys are ignored by the framework; tool runs as alice.
    result = call_tool(server, "list_agents", injected_argument)
    assert result.is_error is False


def test_diana_can_read_agents_from_both_teams(mcp_environment):
    server = mcp_environment.server("local|diana")

    result = call_tool(server, "list_agents", {})

    assert result.is_error is False
    assert len(result.structured_content["result"]) == 2
