import uuid
from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from pydantic import BaseModel
from agent_platform.audit import append_audit_event
from agent_platform.auth import Principal, assert_tool_allowed, resolve_principal
from agent_platform.guardrails import (
    compute_digest,
    guard_sql,
    mask_pii,
    scan_secrets,
    verify_anti_toctou,
)

app = FastAPI(title="Agent Control Plane POC")


class McpCallRequest(BaseModel):
    tool: str
    payload: dict = {}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "control-plane"}


@app.post("/mcp/call")
def mcp_call(
    req: McpCallRequest,
    request: Request,
    principal: Principal = Depends(resolve_principal),
    x_approval_digest: str | None = Header(default=None),
    x_trace_id: str | None = Header(default=None),
) -> dict:
    trace_id = x_trace_id or uuid.uuid4().hex
    digest = compute_digest(req.tool, req.payload)

    def deny(http_status: int, reason: str) -> None:
        append_audit_event(
            role=principal.role,
            tenant_id=principal.tenant_id,
            tool=req.tool,
            decision="DENY",
            reason=reason,
            digest=digest,
            trace_id=trace_id,
            extra={"path": request.url.path, "status": http_status},
        )
        raise HTTPException(status_code=http_status, detail=reason)

    assert_tool_allowed(principal, req.tool)

    try:
        verify_anti_toctou(req.tool, req.payload, x_approval_digest)
    except PermissionError:
        deny(status.HTTP_409_CONFLICT, "DIGEST_MISMATCH_ANTI_TOCTOU")

    try:
        scan_secrets(req.payload)
    except ValueError:
        deny(status.HTTP_403_FORBIDDEN, "SECRET_DETECTED")

    if req.tool == "bi_query":
        sql = str(req.payload.get("sql", ""))
        try:
            enforced_sql = guard_sql(sql)
        except ValueError as exc:
            deny(status.HTTP_403_FORBIDDEN, str(exc))

        mock_rows = [{"id": 1, "email": "alice@example.com", "revenue": 1200}]
        append_audit_event(
            role=principal.role,
            tenant_id=principal.tenant_id,
            tool=req.tool,
            decision="ALLOW",
            reason="BI_READ_ONLY_ENFORCED",
            digest=digest,
            trace_id=trace_id,
            extra={"sql_executed": enforced_sql},
        )
        return {
            "decision": "ALLOW",
            "trace_id": trace_id,
            "tool": "bi_query",
            "sql_executed": enforced_sql,
            "rows": mask_pii(mock_rows),
            "digest": digest,
        }

    branch = str(req.payload.get("branch", ""))
    if branch in {"main", "master"}:
        deny(status.HTTP_403_FORBIDDEN, "DIRECT_MAIN_FORBIDDEN")

    branch_name = branch or "feat/poc-fix"
    append_audit_event(
        role=principal.role,
        tenant_id=principal.tenant_id,
        tool=req.tool,
        decision="ALLOW",
        reason="PR_BRANCH_ALLOWED",
        digest=digest,
        trace_id=trace_id,
        extra={"branch": branch_name},
    )
    return {
        "decision": "ALLOW",
        "trace_id": trace_id,
        "tool": "git_pr",
        "branch": branch_name,
        "digest": digest,
    }
