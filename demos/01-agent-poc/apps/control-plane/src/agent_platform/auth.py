from dataclasses import dataclass
from fastapi import Header, HTTPException, status


@dataclass(frozen=True)
class Principal:
    role: str
    tenant_id: str


ROLE_TOOLS: dict[str, set[str]] = {
    "developer": {"git_pr"},
    "analyst": {"bi_query"},
    "admin": {"git_pr", "bi_query"},
}


def resolve_principal(
    x_agent_role: str | None = Header(default=None),
    x_tenant_id: str | None = Header(default=None),
) -> Principal:
    if not x_agent_role or not x_tenant_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing identity headers (Default Deny)",
        )
    role = x_agent_role.strip().lower()
    if role not in ROLE_TOOLS:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Unknown role: {role}",
        )
    return Principal(role=role, tenant_id=x_tenant_id.strip())


def assert_tool_allowed(principal: Principal, tool: str) -> None:
    if tool not in ROLE_TOOLS.get(principal.role, set()):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Role '{principal.role}' is not allowed to call '{tool}'",
        )
