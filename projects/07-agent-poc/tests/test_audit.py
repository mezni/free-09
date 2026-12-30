import json
from pathlib import Path

from agent_platform.audit import append_audit_event, verify_audit_chain


def test_audit_chain_links_and_verifies(tmp_path: Path) -> None:
    log_path = tmp_path / "audit.jsonl"

    first = append_audit_event(
        role="analyst",
        tenant_id="team-bi",
        tool="bi_query",
        decision="ALLOW",
        reason="OK",
        digest="sha256:aaa",
        audit_path=log_path,
    )
    second = append_audit_event(
        role="analyst",
        tenant_id="team-bi",
        tool="bi_query",
        decision="DENY",
        reason="FORBIDDEN_SQL_STATEMENT",
        digest="sha256:bbb",
        audit_path=log_path,
    )

    assert second["prev_hash"] == first["entry_hash"]
    ok, status = verify_audit_chain(log_path)
    assert ok is True
    assert status == "CHAIN_VALID"


def test_audit_chain_detects_tampering(tmp_path: Path) -> None:
    log_path = tmp_path / "audit.jsonl"
    append_audit_event(
        role="developer",
        tenant_id="team-app",
        tool="git_pr",
        decision="ALLOW",
        reason="OK",
        digest="sha256:ccc",
        audit_path=log_path,
    )

    lines = log_path.read_text(encoding="utf-8").splitlines()
    tampered = json.loads(lines[0])
    tampered["decision"] = "DENY"
    lines[0] = json.dumps(tampered)
    log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    ok, status = verify_audit_chain(log_path)
    assert ok is False
    assert status.startswith("HASH_MISMATCH_AT_LINE_")
