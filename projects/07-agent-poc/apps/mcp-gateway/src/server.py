from __future__ import annotations

from typing import Any
import httpx
from fastapi.responses import StreamingResponse

from fastapi import FastAPI, Header, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from src.client import ControlPlaneClient

app = FastAPI(title="Agent Harness MCP Gateway", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=[
        "Content-Type",
        "X-Agent-Role",
        "X-Tenant-Id",
        "X-Approval-Digest",
        "X-Trace-Id",
    ],
)

_client = ControlPlaneClient()


class GatewayCallRequest(BaseModel):
    tool: str = Field(..., min_length=1)
    payload: dict[str, Any] = Field(default_factory=dict)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "mcp-gateway"}


import asyncio
from fastapi.responses import StreamingResponse


@app.get("/mcp")
async def mcp_sse(request: Request) -> StreamingResponse:
    async def event_stream():
        yield "event: endpoint\ndata: /mcp\n\n"
        while not await request.is_disconnected():
            yield ": keepalive\n\n"
            await asyncio.sleep(15)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.get("/mcp/tools")
def list_tools() -> dict[str, list[dict[str, str]]]:
    return {
        "tools": [
            {"name": "bi_query", "description": "Read-only BI query with LIMIT and PII masking"},
            {"name": "git_pr", "description": "Feature-branch PR workflow (main/master blocked)"},
        ]
    }


@app.post("/mcp/call")
def call_tool(
    req: GatewayCallRequest,
    request: Request,
    x_agent_role: str | None = Header(default=None),
    x_tenant_id: str | None = Header(default=None),
    x_approval_digest: str | None = Header(default=None),
) -> JSONResponse:
    status_code, body = _client.forward_call(
        tool=req.tool,
        payload=req.payload,
        x_agent_role=x_agent_role,
        x_tenant_id=x_tenant_id,
        x_approval_digest=x_approval_digest,
        x_trace_id=request.headers.get("X-Trace-Id"),
    )
    return JSONResponse(status_code=status_code, content=body)


@app.get("/audit/recent")
def recent_audit(limit: int = 20) -> JSONResponse:
    status_code, body = _client.fetch_recent_audit(limit=limit)
    return JSONResponse(status_code=status_code, content=body)


@app.get("/logs/recent")
def recent_logs(lines: int = 50) -> JSONResponse:
    with httpx.Client(timeout=_client.timeout_s) as client:
        resp = client.get(f"{_client.base_url}/logs/recent", params={"lines": lines})
    return JSONResponse(
        status_code=resp.status_code, content=resp.json() if resp.content else {"lines": []}
    )


@app.get("/audit/stream")
async def stream_audit(request: Request, limit: int = 20) -> StreamingResponse:
    async def proxy():
        async with httpx.AsyncClient(timeout=None) as client:
            async with client.stream(
                "GET", f"{_client.base_url}/audit/stream", params={"limit": limit}
            ) as resp:
                async for chunk in resp.aiter_raw():
                    if await request.is_disconnected():
                        break
                    if chunk:
                        yield chunk

    return StreamingResponse(
        proxy(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
