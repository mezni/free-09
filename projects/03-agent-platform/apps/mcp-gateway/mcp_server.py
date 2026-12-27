import os

import httpx
from fastmcp import FastMCP


PLATFORM_API = os.getenv(
    "PLATFORM_API",
    "http://127.0.0.1:8000",
).rstrip("/")

HTTP_TIMEOUT = float(os.getenv("PLATFORM_API_TIMEOUT", "30"))

mcp = FastMCP("Enterprise Agent Platform")


def api_request(
    method: str,
    path: str,
    *,
    json: dict | None = None,
) -> dict | list:
    """Send an HTTP request to the Platform API."""
    try:
        response = httpx.request(
            method=method,
            url=f"{PLATFORM_API}{path}",
            json=json,
            timeout=HTTP_TIMEOUT,
        )
        response.raise_for_status()
        return response.json()

    except httpx.HTTPStatusError as exc:
        try:
            detail = exc.response.json().get(
                "detail",
                exc.response.text,
            )
        except ValueError:
            detail = exc.response.text

        raise RuntimeError(
            f"Platform API returned HTTP {exc.response.status_code}: {detail}"
        ) from exc

    except httpx.RequestError as exc:
        raise RuntimeError(
            f"Cannot communicate with Platform API at {PLATFORM_API}: {exc}"
        ) from exc


@mcp.tool
def list_agents() -> list:
    """List enabled agents available on the platform."""
    result = api_request("GET", "/agents")

    if not isinstance(result, list):
        raise RuntimeError("Unexpected agent catalog response")

    return result


@mcp.tool
def invoke_agent(
    code: str,
    agent: str = "code-review-agent",
    user: str = "demo-developer",
) -> dict:
    """Invoke a registered agent through the Platform API."""
    result = api_request(
        "POST",
        "/executions",
        json={
            "agent": agent,
            "code": code,
            "user": user,
        },
    )

    if not isinstance(result, dict):
        raise RuntimeError("Unexpected execution response")

    return result


@mcp.tool
def get_execution(execution_id: str) -> dict:
    """Retrieve an execution from the platform audit store."""
    result = api_request(
        "GET",
        f"/executions/{execution_id}",
    )

    if not isinstance(result, dict):
        raise RuntimeError("Unexpected execution response")

    return result


if __name__ == "__main__":
    mcp.run()
