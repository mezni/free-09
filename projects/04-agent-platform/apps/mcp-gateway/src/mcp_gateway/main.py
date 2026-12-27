import os
from urllib.parse import quote

import httpx
from fastmcp import FastMCP

mcp = FastMCP("Enterprise Agent Platform")
API_BASE = os.getenv("PLATFORM_API", "http://127.0.0.1:8000").rstrip("/")


@mcp.tool()
def list_agents() -> list[dict]:
    """List agents currently published by the Enterprise Agent Platform."""
    response = httpx.get(f"{API_BASE}/agents", timeout=10)
    response.raise_for_status()
    return response.json()


@mcp.tool()
def invoke_agent(code: str, agent: str = "code-review-agent") -> dict:
    """Invoke a published agent with source code supplied by the caller."""
    response = httpx.post(
        f"{API_BASE}/executions",
        json={"agent": agent, "code": code},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


@mcp.tool()
def get_execution(execution_id: str) -> dict:
    """Retrieve the result and audit metadata for an execution."""
    safe_id = quote(execution_id, safe="")
    response = httpx.get(f"{API_BASE}/executions/{safe_id}", timeout=10)
    response.raise_for_status()
    return response.json()


if __name__ == "__main__":
    mcp.run(transport="stdio")
