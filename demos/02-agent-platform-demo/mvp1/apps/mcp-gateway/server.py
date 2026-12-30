"""Serveur MCP (stdio) : relaie VS Code / Copilot vers l'API."""
import os
import httpx
from mcp.server.fastmcp import FastMCP

API = os.getenv("API_URL", "http://127.0.0.1:8000")
USER = os.getenv("DEMO_USER", "alice.dev")
mcp = FastMCP("agent-platform")


def call(method, path, **kw):
    tok = httpx.get(f"{API}/demo/tokens").json()[USER]
    r = httpx.request(method, API + path, headers={"x-token": tok}, **kw)
    return r.json() if r.is_success else {"error": r.status_code, **r.json()}


@mcp.tool()
def list_agents() -> list:
    """Liste les agents disponibles."""
    return call("GET", "/agents")


@mcp.tool()
def invoke_agent(repo: str, request: str) -> dict:
    """Demande une évolution sur un dépôt (l'approbation reste humaine)."""
    return call("POST", "/executions", json={"repo": repo, "request": request})


@mcp.tool()
def get_execution(execution_id: str) -> dict:
    """Retourne l'état d'une exécution."""
    return call("GET", f"/executions/{execution_id}")


if __name__ == "__main__":
    mcp.run()
