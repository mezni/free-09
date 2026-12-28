from __future__ import annotations

import hashlib
import importlib
import json
import sys
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
CP_SRC = ROOT / "apps" / "control-plane" / "src"
if str(CP_SRC) not in sys.path:
    sys.path.insert(0, str(CP_SRC))


def _load_client(tmp_path: Path, monkeypatch):
    audit_file = tmp_path / "audit.jsonl"
    monkeypatch.setenv("AUDIT_LOG_PATH", str(audit_file))
    import agent_platform.audit as audit_mod
    import agent_platform.main as main_mod

    importlib.reload(audit_mod)
    main_mod = importlib.reload(main_mod)
    return TestClient(main_mod.app), audit_file


def test_default_deny_and_sql_guardrails(tmp_path: Path, monkeypatch) -> None:
    client, audit_file = _load_client(tmp_path, monkeypatch)

    # Missing headers -> 401 Default Deny
    assert client.post("/mcp/call", json={"tool": "bi_query", "payload": {}}).status_code == 401

    # DROP TABLE -> 403 + audit DENY
    denied = client.post(
        "/mcp/call",
        headers={"X-Agent-Role": "analyst", "X-Tenant-Id": "team-bi"},
        json={"tool": "bi_query", "payload": {"sql": "DROP TABLE users"}},
    )
    assert denied.status_code == 403

    # Nominal SELECT -> LIMIT enforced + PII masked
    allowed = client.post(
        "/mcp/call",
        headers={"X-Agent-Role": "analyst", "X-Tenant-Id": "team-bi"},
        json={"tool": "bi_query", "payload": {"sql": "SELECT id, email FROM sales"}},
    )
    assert allowed.status_code == 200
    body = allowed.json()
    assert "LIMIT 100" in body["sql_executed"]
    assert body["rows"][0]["email"] == "***REDACTED***"

    # Anti-TOCTOU mismatch -> 409
    conflict = client.post(
        "/mcp/call",
        headers={
            "X-Agent-Role": "analyst",
            "X-Tenant-Id": "team-bi",
            "X-Approval-Digest": "stale-digest",
        },
        json={"tool": "bi_query", "payload": {"sql": "SELECT 1"}},
    )
    assert conflict.status_code == 409

    # Verify WORM hash chain
    lines = [
        json.loads(line) for line in audit_file.read_text(encoding="utf-8").splitlines() if line
    ]
    assert len(lines) == 3
    prev = "GENESIS"
    for entry in lines:
        assert entry["prev_hash"] == prev
        stored_hash = entry["entry_hash"]
        copy = {k: v for k, v in entry.items() if k != "entry_hash"}
        expected_hash = hashlib.sha256(
            json.dumps(copy, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()
        assert stored_hash == expected_hash
        prev = stored_hash
