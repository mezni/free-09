from pathlib import Path

import pytest
from agent_platform.audit import verify_audit_chain
from agent_platform.main import app
from fastapi.testclient import TestClient


@pytest.fixture()
def client(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> TestClient:
    audit_file = tmp_path / "audit.jsonl"
    monkeypatch.setenv("AUDIT_LOG_PATH", str(audit_file))
    return TestClient(app)


def test_default_deny_401_and_rbac_403(client: TestClient) -> None:
    res_401 = client.post("/mcp/call", json={"tool": "bi_query", "payload": {"sql": "SELECT 1"}})
    assert res_401.status_code == 401
    assert res_401.json()["decision"] == "DENY"

    res_403 = client.post(
        "/mcp/call",
        headers={"X-Agent-Role": "analyst", "X-Tenant-Id": "team-bi"},
        json={"tool": "git_pr", "payload": {"branch": "feat/x"}},
    )
    assert res_403.status_code == 403


def test_bi_query_masks_pii_and_blocks_drop(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    audit_file = tmp_path / "audit.jsonl"
    monkeypatch.setenv("AUDIT_LOG_PATH", str(audit_file))

    ok = client.post(
        "/mcp/call",
        headers={"X-Agent-Role": "analyst", "X-Tenant-Id": "team-bi"},
        json={"tool": "bi_query", "payload": {"sql": "SELECT id, email, revenue FROM sales"}},
    )
    assert ok.status_code == 200
    assert ok.json()["rows"][0]["email"] == "***REDACTED***"

    denied = client.post(
        "/mcp/call",
        headers={"X-Agent-Role": "analyst", "X-Tenant-Id": "team-bi"},
        json={"tool": "bi_query", "payload": {"sql": "DROP TABLE users"}},
    )
    assert denied.status_code == 403

    chain_ok, status_msg = verify_audit_chain(audit_file)
    assert chain_ok is True
    assert status_msg == "CHAIN_VALID"


def test_anti_toctou_409(client: TestClient) -> None:
    res = client.post(
        "/mcp/call",
        headers={
            "X-Agent-Role": "developer",
            "X-Tenant-Id": "team-app",
            "X-Approval-Digest": "sha256:stale",
        },
        json={"tool": "git_pr", "payload": {"branch": "feat/tests"}},
    )
    assert res.status_code == 409
