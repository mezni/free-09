from __future__ import annotations

import os
from pathlib import Path
from typing import Any
from uuid import uuid4
import asyncio
import json
from fastapi.responses import StreamingResponse

from fastapi import FastAPI, Header, HTTPException, Query, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from agent_platform.audit import DEFAULT_AUDIT_PATH, append_audit_event, read_recent_audit_events
from agent_platform.auth import authorize_mcp_call
from agent_platform.factory import build_adapters
from agent_platform.guardrails import (
    compute_digest,
    guard_branch,
    guard_sql,
    mask_pii,
    scan_secrets,
    verify_anti_toctou,
)

app = FastAPI(title="Agent Harness Control Plane", version="0.1.0")
_adapters = build_adapters()


class McpCallRequest(BaseModel):
    tool: str = Field(..., min_length=1)
    payload: dict[str, Any] = Field(default_factory=dict)


def _audit_path() -> Path:
    configured = os.getenv("AUDIT_LOG_PATH")
    return Path(configured) if configured else DEFAULT_AUDIT_PATH


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "environment": _adapters.environment}


@app.post("/mcp/call")
def mcp_call(
    req: McpCallRequest,
    request: Request,
    x_agent_role: str | None = Header(default=None),
    x_tenant_id: str | None = Header(default=None),
    x_approval_digest: str | None = Header(default=None),
) -> JSONResponse:
    trace_id = request.headers.get("X-Trace-Id") or str(uuid4())
    digest = compute_digest(req.tool, req.payload)
    role_for_audit = (x_agent_role or "anonymous").strip().lower() or "anonymous"
    tenant_for_audit = (x_tenant_id or "unknown").strip() or "unknown"

    try:
        principal = authorize_mcp_call(x_agent_role, x_tenant_id, req.tool, req.payload)
        verify_anti_toctou(req.tool, req.payload, x_approval_digest)
        scan_secrets(req.payload)

        if req.tool == "bi_query":
            raw_sql = str(req.payload.get("sql", ""))
            enforced_sql = guard_sql(raw_sql, default_limit=100, max_limit=500)
            # Local POC mock rows; swap with read-only PostgreSQL query in full DB wiring.
            raw_rows = [
                {"id": 1, "email": "alice@example.com", "revenue": 12400},
                {"id": 2, "email": "bob@example.com", "revenue": 8300},
            ]
            rows = mask_pii(raw_rows)
            append_audit_event(
                role=principal.role,
                tenant_id=principal.tenant_id,
                tool=req.tool,
                decision="ALLOW",
                reason="BI_QUERY_OK",
                digest=digest,
                trace_id=trace_id,
                audit_path=_audit_path(),
            )
            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "decision": "ALLOW",
                    "trace_id": trace_id,
                    "tool": req.tool,
                    "digest": digest,
                    "sql_executed": enforced_sql,
                    "rows": rows,
                },
            )

        if req.tool == "git_pr":
            branch = guard_branch(str(req.payload.get("branch", "")))
            append_audit_event(
                role=principal.role,
                tenant_id=principal.tenant_id,
                tool=req.tool,
                decision="ALLOW",
                reason="GIT_PR_BRANCH_OK",
                digest=digest,
                trace_id=trace_id,
                audit_path=_audit_path(),
            )
            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content={
                    "decision": "ALLOW",
                    "trace_id": trace_id,
                    "tool": req.tool,
                    "digest": digest,
                    "branch": branch,
                },
            )

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"UNSUPPORTED_TOOL:{req.tool}",
        )

    except HTTPException as exc:
        append_audit_event(
            role=role_for_audit,
            tenant_id=tenant_for_audit,
            tool=req.tool,
            decision="DENY",
            reason=str(exc.detail),
            digest=digest,
            trace_id=trace_id,
            extra={"status_code": exc.status_code},
            audit_path=_audit_path(),
        )
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "decision": "DENY",
                "trace_id": trace_id,
                "tool": req.tool,
                "digest": digest,
                "detail": exc.detail,
            },
        )


@app.get("/audit/recent")
def audit_recent(
    limit: int = Query(default=20, ge=1, le=200),
) -> JSONResponse:
    result = read_recent_audit_events(_audit_path(), limit=limit)
    return JSONResponse(status_code=status.HTTP_200_OK, content=result)


@app.get("/audit/stream")
async def audit_stream(
    request: Request, limit: int = Query(default=20, ge=1, le=200)
) -> StreamingResponse:
    """Stream SHA-256 WORM audit entries over SSE as new lines are appended."""
    path = _audit_path()

    async def event_generator():
        initial = read_recent_audit_events(path, limit=limit)
        entries = list(reversed(initial["entries"]))
        last_seen = initial["total_entries"]
        yield f"event: status\ndata: {json.dumps({'chain_valid': initial['chain_valid'], 'chain_status': initial['chain_status'], 'total_entries': last_seen})}\n\n"
        for entry in entries:
            yield f"id: {entry['entry_hash']}\nevent: audit\ndata: {json.dumps(entry)}\n\n"

        while not await request.is_disconnected():
            await asyncio.sleep(1.0)
            if not path.exists():
                continue
            lines = [l.strip() for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
            if len(lines) > last_seen:
                current = read_recent_audit_events(path, limit=len(lines) - last_seen)
                for entry in reversed(current["entries"]):
                    yield f"id: {entry['entry_hash']}\nevent: audit\ndata: {json.dumps(entry)}\n\n"
                last_seen = len(lines)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.get("/logs/recent")
def logs_recent(lines: int = Query(default=50, ge=1, le=200)) -> JSONResponse:
    """Return the last N JSONL audit/event lines formatted as structured log records."""
    path = _audit_path()
    if not path.exists():
        return JSONResponse(status_code=200, content={"lines": []})
    raw = [l.strip() for l in path.read_text(encoding="utf-8").splitlines() if l.strip()][-lines:]
    records = []
    for line in raw:
        try:
            rec = json.loads(line)
            records.append(
                {
                    "timestamp": rec.get("timestamp", ""),
                    "level": "WARN" if rec.get("decision") == "DENY" else "INFO",
                    "trace_id": rec.get("trace_id", ""),
                    "message": f"{rec.get('decision')} {rec.get('tool')} ({rec.get('role')}/{rec.get('tenant_id')}): {rec.get('reason')}",
                }
            )
        except json.JSONDecodeError:
            records.append({"timestamp": "", "level": "INFO", "trace_id": "", "message": line})
    return JSONResponse(status_code=200, content={"lines": list(reversed(records))})
