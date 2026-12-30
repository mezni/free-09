import pytest
from agent_platform.guardrails import (
    compute_digest,
    guard_branch,
    guard_sql,
    mask_pii,
    scan_secrets,
    verify_anti_toctou,
)
from fastapi import HTTPException


def test_digest_is_order_independent() -> None:
    d1 = compute_digest("bi_query", {"sql": "SELECT 1", "limit": 10})
    d2 = compute_digest("bi_query", {"limit": 10, "sql": "SELECT 1"})
    assert d1 == d2


def test_anti_toctou_rejects_stale_digest_409() -> None:
    payload = {"branch": "feat/tests"}
    with pytest.raises(HTTPException) as exc:
        verify_anti_toctou("git_pr", payload, "sha256:stale")
    assert exc.value.status_code == 409
    assert exc.value.detail == "DIGEST_MISMATCH_ANTI_TOCTOU"


def test_guard_sql_blocks_drop_and_enforces_limit() -> None:
    with pytest.raises(HTTPException) as exc:
        guard_sql("DROP TABLE users")
    assert exc.value.status_code == 403
    assert exc.value.detail == "FORBIDDEN_SQL_STATEMENT"

    enforced = guard_sql("SELECT id, email FROM sales", default_limit=100, max_limit=500)
    assert enforced.endswith("LIMIT 100")

    clamped = guard_sql("SELECT id FROM sales LIMIT 9999", default_limit=100, max_limit=500)
    assert clamped.endswith("LIMIT 500")


def test_guard_branch_blocks_main() -> None:
    with pytest.raises(HTTPException) as exc:
        guard_branch("refs/heads/main")
    assert exc.value.status_code == 403
    assert exc.value.detail == "DIRECT_MAIN_BRANCH_FORBIDDEN"


def test_scan_secrets_and_mask_pii() -> None:
    with pytest.raises(HTTPException) as exc:
        scan_secrets({"note": "AKIAIOSFODNN7EXAMPLE"})
    assert exc.value.status_code == 403

    rows = [{"id": 1, "email": "alice@example.com", "summary": "contact bob@corp.io", "total": 42}]
    masked = mask_pii(rows)
    assert masked[0]["email"] == "***REDACTED***"
    assert masked[0]["summary"] == "contact ***REDACTED***"
    assert masked[0]["total"] == 42
