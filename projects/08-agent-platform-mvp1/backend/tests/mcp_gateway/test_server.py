from unittest.mock import Mock

import anyio
from mcp.server import MCPServer

from agent_platform.application.mcp_gateway.tool_catalog import (
    MCP_TOOL_CATALOG,
)
from agent_platform.infrastructure.mcp.handlers import register_mcp_tools


def build_server() -> MCPServer:
    server = MCPServer("agent-platform-test")

    register_mcp_tools(
        server=server,
        registry_service=Mock(),
        execution_service=Mock(),
        actor_resolver=Mock(),
    )

    return server


def test_server_registers_all_catalog_tools() -> None:
    server = build_server()

    async def get_tool_names() -> set[str]:
        tools = await server.list_tools()
        return {tool.name for tool in tools}

    registered_names = anyio.run(get_tool_names)
    catalog_names = {item.name for item in MCP_TOOL_CATALOG}

    assert registered_names == catalog_names


def test_tool_names_are_unique() -> None:
    server = build_server()

    async def get_tool_names() -> list[str]:
        tools = await server.list_tools()
        return [tool.name for tool in tools]

    names = anyio.run(get_tool_names)

    assert len(names) == len(set(names))


def test_context_is_not_exposed_as_tool_argument() -> None:
    server = build_server()

    async def get_schemas() -> dict[str, dict]:
        tools = await server.list_tools()
        return {tool.name: tool.input_schema for tool in tools}

    schemas = anyio.run(get_schemas)

    for schema in schemas.values():
        properties = schema.get("properties", {})
        assert "ctx" not in properties
        assert "tenant_id" not in properties
        assert "user_id" not in properties
        assert "subject" not in properties


def test_list_agents_exposes_only_team_filter() -> None:
    server = build_server()

    async def get_schema() -> dict:
        tools = await server.list_tools()
        tool = next(item for item in tools if item.name == "list_agents")
        return tool.input_schema

    schema = anyio.run(get_schema)

    assert set(schema.get("properties", {})) == {"team_id"}


def test_get_agent_exposes_agent_id() -> None:
    server = build_server()

    async def get_schema() -> dict:
        tools = await server.list_tools()
        tool = next(item for item in tools if item.name == "get_agent")
        return tool.input_schema

    schema = anyio.run(get_schema)

    assert set(schema.get("properties", {})) == {"agent_id"}


def test_invoke_agent_exposes_expected_arguments() -> None:
    server = build_server()

    async def get_schema() -> dict:
        tools = await server.list_tools()
        tool = next(item for item in tools if item.name == "invoke_agent")
        return tool.input_schema

    schema = anyio.run(get_schema)

    assert set(schema.get("properties", {})) == {
        "agent_id",
        "agent_version_id",
        "task",
    }


def test_get_execution_exposes_execution_id() -> None:
    server = build_server()

    async def get_schema() -> dict:
        tools = await server.list_tools()
        tool = next(item for item in tools if item.name == "get_execution")
        return tool.input_schema

    schema = anyio.run(get_schema)

    assert set(schema.get("properties", {})) == {"execution_id"}
