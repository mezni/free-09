from dataclasses import dataclass

from pydantic import BaseModel

from agent_platform.application.mcp_gateway.contracts import (
    GetAgentRequest,
    GetExecutionRequest,
    InvokeAgentRequest,
    ListAgentsRequest,
)


@dataclass(frozen=True, slots=True)
class MCPToolDefinition:
    name: str
    description: str
    input_model: type[BaseModel]


MCP_TOOL_CATALOG: tuple[MCPToolDefinition, ...] = (
    MCPToolDefinition(
        name="list_agents",
        description=(
            "List agents accessible to the authenticated developer. "
            "An optional team filter can narrow the results."
        ),
        input_model=ListAgentsRequest,
    ),
    MCPToolDefinition(
        name="get_agent",
        description=("Retrieve agent details for the authenticated developer."),
        input_model=GetAgentRequest,
    ),
    MCPToolDefinition(
        name="invoke_agent",
        description=(
            "Submit a task to an authorized agent version for asynchronous "
            "execution. Returns an execution identifier."
        ),
        input_model=InvokeAgentRequest,
    ),
    MCPToolDefinition(
        name="get_execution",
        description=(
            "Retrieve the status and details of an execution accessible "
            "to the authenticated developer."
        ),
        input_model=GetExecutionRequest,
    ),
)


def get_tool_definition(name: str) -> MCPToolDefinition:
    for definition in MCP_TOOL_CATALOG:
        if definition.name == name:
            return definition

    raise ValueError(f"Unknown MCP tool: {name}")
