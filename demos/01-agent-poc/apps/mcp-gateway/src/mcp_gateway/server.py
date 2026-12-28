from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from mcp_gateway.client import call_tool

app = FastAPI(title="MCP Gateway POC")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ToolCallRequest(BaseModel):
    tool: str
    payload: dict = {}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "mcp-gateway"}


@app.get("/mcp/tools")
def list_tools() -> dict[str, list[str]]:
    return {"tools": ["git_pr", "bi_query"]}


@app.options("/mcp/call")
async def mcp_call_options():
    return JSONResponse({"message": "OK"}, status_code=200)


@app.post("/mcp/call")
async def mcp_call(
    req: ToolCallRequest,
    x_agent_role: str = Header(default="developer"),
    x_tenant_id: str = Header(default="team-app"),
) -> dict:
    if req.tool not in {"git_pr", "bi_query"}:
        raise HTTPException(status_code=400, detail="Unknown tool")
    return await call_tool(
        req.tool,
        req.payload,
        {"X-Agent-Role": x_agent_role, "X-Tenant-Id": x_tenant_id},
    )
