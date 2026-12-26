import os
from typing import Any

from fastmcp import FastMCP

from agent_platform.mcp_gateway.client import (
    PlatformApiClient,
    PlatformApiError,
)


def build_mcp_server(
    api_client: PlatformApiClient | None = None,
) -> FastMCP:
    client = api_client or PlatformApiClient(
        base_url=os.getenv(
            "PLATFORM_API_URL",
            "http://127.0.0.1:8000",
        )
    )

    requested_by = os.getenv(
        "MCP_REQUESTED_BY",
        "vscode-local-user",
    )

    mcp = FastMCP("Agent Platform")

    @mcp.tool
    async def list_agents() -> dict[str, Any]:
        """List published agents available on the Agent Platform.

        Returns agent names, versions, descriptions and capabilities.
        """
        try:
            agents = await client.list_agents()

            published_agents = [
                {
                    "name": agent.get("name"),
                    "version": agent.get("version"),
                    "description": agent.get("description"),
                    "capabilities": agent.get("capabilities", []),
                }
                for agent in agents
                if str(agent.get("status", "")).lower() == "published"
            ]

            return {
                "status": "success",
                "agents": published_agents,
                "count": len(published_agents),
            }

        except PlatformApiError as exc:
            return {
                "status": "error",
                "message": str(exc),
            }

    @mcp.tool
    async def run_agent(
        agent_name: str,
        input_payload: dict[str, Any],
    ) -> dict[str, Any]:
        """Execute a published agent through the Agent Platform.

        Args:
            agent_name: Exact registered agent name.
            input_payload: JSON object containing the agent input.

        Returns the execution ID, status, findings and execution result.
        """
        if not agent_name.strip():
            return {
                "status": "error",
                "message": "agent_name cannot be empty.",
            }

        try:
            execution = await client.execute_agent(
                agent_name=agent_name,
                input_payload=input_payload,
                requested_by=requested_by,
            )

            return {
                "status": execution.get("status", "unknown"),
                "execution_id": execution.get("id"),
                "agent_name": execution.get("agent_name"),
                "agent_version": execution.get("agent_version"),
                "result": execution.get("result"),
                "error_message": execution.get("error_message"),
            }

        except PlatformApiError as exc:
            return {
                "status": "error",
                "message": str(exc),
            }

    return mcp
