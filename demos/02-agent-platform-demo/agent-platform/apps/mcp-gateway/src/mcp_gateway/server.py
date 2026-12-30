import os
import httpx
from mcp.server.fastmcp import FastMCP

API = os.getenv("API_URL", "http://127.0.0.1:8000")
USER = os.getenv("DEMO_USER", "alice.dev")
mcp = FastMCP("agent-platform")


def call(method, path, body=None):
    tok = httpx.get(f"{API}/demo/tokens").json()[USER]
    r = httpx.request(method, API + path, headers={"x-token": tok}, json=body, timeout=30)
    return r.json() if r.is_success else {"error": r.status_code, "detail": r.json().get("detail")}


@mcp.tool()
def get_context(repo: str) -> dict:
    """Connaissances d'entreprise autorisées et fichiers du dépôt. À appeler en premier."""
    return call("GET", f"/context/{repo}")


@mcp.tool()
def propose_change(repo: str, path: str, content: str, request: str, run_id: str | None = None) -> dict:
    """Propose le contenu complet d'un fichier. Passer run_id pour réviser."""
    return call("POST", "/changes", {"repo": repo, "path": path, "content": content, "request": request, "run_id": run_id})


@mcp.tool()
def get_change(run_id: str) -> dict:
    """Lit un changement proposé."""
    return call("GET", f"/changes/{run_id}")


@mcp.tool()
def submit_review(run_id: str, approved: bool, comments: str) -> dict:
    """Enregistre la revue d'un changement."""
    return call("POST", f"/changes/{run_id}/review", {"approved": approved, "comments": comments})


if __name__ == "__main__":
    mcp.run()
