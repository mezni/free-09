from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from fastapi import HTTPException, status


@dataclass(frozen=True)
class Principal:
    """Server-derived caller identity (never trusted from LLM prompt text)."""

    role: str
    tenant_id: str
    subject: str = "local-header-principal"


ROLE_TOOLS: dict[str, frozenset[str]] = {
    "analyst": frozenset({"bi_query"}),
    "developer": frozenset({"git_pr"}),
    "admin": frozenset({"bi_query", "git_pr"}),
}

TOOL_TENANT_SCOPES: dict[str, frozenset[str]] = {
    "bi_query": frozenset({"team-bi", "platform-admin"}),
    "git_pr": frozenset({"team-app", "platform-admin"}),
}


def resolve_principal(
    x_agent_role: str | None,
    x_tenant_id: str | None,
    subject: str = "local-header-principal",
) -> Principal:
    """Fail closed (401) if required identity headers are missing or blank."""
    role = (x_agent_role or "").strip().lower()
    tenant_id = (x_tenant_id or "").strip()

    if not role or not tenant_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="DEFAULT_DENY_MISSING_IDENTITY_HEADERS",
        )

    return Principal(role=role, tenant_id=tenant_id, subject=subject.strip() or "unknown")


def assert_tool_allowed(principal: Principal, tool: str) -> None:
    """Enforce allowlist RBAC (403) per server-derived principal."""
    allowed_tools = ROLE_TOOLS.get(principal.role)
    if allowed_tools is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"UNKNOWN_ROLE:{principal.role}",
        )

    tool_name = tool.strip()
    if tool_name not in allowed_tools:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"TOOL_NOT_ALLOWED_FOR_ROLE:{principal.role}:{tool_name}",
        )


def assert_tenant_scope(
    principal: Principal,
    tool: str,
    payload: Mapping[str, object] | None = None,
) -> None:
    """Enforce ABAC tenant isolation across tool scopes and payload overrides."""
    if principal.role == "admin":
        return

    allowed_tenants = TOOL_TENANT_SCOPES.get(tool.strip())
    if allowed_tenants is not None and principal.tenant_id not in allowed_tenants:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"TENANT_SCOPE_VIOLATION:{principal.tenant_id}:{tool.strip()}",
        )

    if payload:
        payload_tenant = payload.get("tenant_id")
        if isinstance(payload_tenant, str) and payload_tenant.strip():
            if payload_tenant.strip() != principal.tenant_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="PAYLOAD_TENANT_MISMATCH",
                )


def authorize_mcp_call(
    x_agent_role: str | None,
    x_tenant_id: str | None,
    tool: str,
    payload: Mapping[str, object] | None = None,
    subject: str = "local-header-principal",
) -> Principal:
    """Single entry point: authenticate (401), check RBAC (403), verify ABAC (403)."""
    principal = resolve_principal(x_agent_role, x_tenant_id, subject=subject)
    assert_tool_allowed(principal, tool)
    assert_tenant_scope(principal, tool, payload=payload)
    return principal
