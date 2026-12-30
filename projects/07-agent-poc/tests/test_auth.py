import pytest
from agent_platform.auth import authorize_mcp_call, resolve_principal
from fastapi import HTTPException


def test_missing_headers_default_deny_401() -> None:
    with pytest.raises(HTTPException) as exc:
        resolve_principal(None, "team-bi")
    assert exc.value.status_code == 401
    assert exc.value.detail == "DEFAULT_DENY_MISSING_IDENTITY_HEADERS"


def test_analyst_can_call_bi_query_in_bi_tenant() -> None:
    principal = authorize_mcp_call(
        "analyst",
        "team-bi",
        "bi_query",
        payload={"sql": "SELECT 1"},
    )
    assert principal.role == "analyst"
    assert principal.tenant_id == "team-bi"


def test_analyst_blocked_from_git_pr_403() -> None:
    with pytest.raises(HTTPException) as exc:
        authorize_mcp_call("analyst", "team-bi", "git_pr", payload={"branch": "feat/x"})
    assert exc.value.status_code == 403
    assert "TOOL_NOT_ALLOWED_FOR_ROLE" in str(exc.value.detail)


def test_cross_tenant_header_blocked_403() -> None:
    with pytest.raises(HTTPException) as exc:
        authorize_mcp_call("developer", "team-bi", "git_pr", payload={"branch": "feat/x"})
    assert exc.value.status_code == 403
    assert "TENANT_SCOPE_VIOLATION" in str(exc.value.detail)


def test_payload_tenant_spoofing_blocked_403() -> None:
    with pytest.raises(HTTPException) as exc:
        authorize_mcp_call(
            "developer",
            "team-app",
            "git_pr",
            payload={"branch": "feat/x", "tenant_id": "team-bi"},
        )
    assert exc.value.status_code == 403
    assert exc.value.detail == "PAYLOAD_TENANT_MISMATCH"
