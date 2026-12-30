import pytest

from agent_platform.application.mcp_gateway.tool_catalog import (
    MCP_TOOL_CATALOG,
    get_tool_definition,
)


def test_catalog_contains_expected_tools() -> None:
    names = {tool.name for tool in MCP_TOOL_CATALOG}

    assert names == {
        "list_agents",
        "get_agent",
        "invoke_agent",
        "get_execution",
    }


def test_tool_names_are_unique() -> None:
    names = [tool.name for tool in MCP_TOOL_CATALOG]

    assert len(names) == len(set(names))


@pytest.mark.parametrize(
    "name",
    [
        "list_agents",
        "get_agent",
        "invoke_agent",
        "get_execution",
    ],
)
def test_get_tool_definition(name: str) -> None:
    definition = get_tool_definition(name)

    assert definition.name == name
    assert definition.description
    assert definition.input_model is not None


def test_unknown_tool_raises_error() -> None:
    with pytest.raises(ValueError, match="Unknown MCP tool"):
        get_tool_definition("delete_everything")
