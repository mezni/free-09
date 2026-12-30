from mcp.server import MCPServer

from agent_platform.application.executions.service import ExecutionService
from agent_platform.application.registry.service import AgentRegistryService
from agent_platform.infrastructure.mcp.handlers import (
    ActorResolver,
    register_mcp_tools,
)


def create_mcp_server(
    registry_service: AgentRegistryService,
    execution_service: ExecutionService,
    actor_resolver: ActorResolver,
) -> MCPServer:
    """Build the MCP server and register its tools."""

    server = MCPServer(
        name="agent-platform",
        instructions=(
            "Enterprise Agent Platform MCP server. "
            "Use the available tools to discover agents and inspect "
            "authorized executions. Never assume access to an agent "
            "or execution without checking its availability."
        ),
    )

    register_mcp_tools(
        server=server,
        registry_service=registry_service,
        execution_service=execution_service,
        actor_resolver=actor_resolver,
    )

    return server
