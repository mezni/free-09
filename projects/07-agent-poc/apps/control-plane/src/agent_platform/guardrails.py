from __future__ import annotations

import hashlib
import hmac
import json
import re
from typing import Any

from fastapi import HTTPException, status

SECRET_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN [A-Z0-9 ]+ PRIVATE KEY-----"),
    re.compile(
        r"(?i)\b(?:api[_-]?key|secret|password|bearer)\s*[:=]\s*['\"]?[A-Za-z0-9_\-\.]{12,}"
    ),
)

FORBIDDEN_SQL_PATTERN = re.compile(
    r"\b(?:INSERT|UPDATE|DELETE|DROP|ALTER|TRUNCATE|CREATE|GRANT|REVOKE|COPY|ATTACH|DETACH)\b",
    re.IGNORECASE,
)

LIMIT_PATTERN = re.compile(r"\blimit\s+(\d+)\b", re.IGNORECASE)
EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

SENSITIVE_KEYS: frozenset[str] = frozenset(
    {"email", "ssn", "phone", "phone_number", "credit_card", "password", "secret", "token"}
)

PROTECTED_BRANCHES: frozenset[str] = frozenset({"main", "master"})


def compute_digest(tool: str, payload: dict[str, Any]) -> str:
    """Compute canonical SHA-256 digest binding tool name and payload."""
    canonical = json.dumps(
        {"tool": tool.strip(), "payload": payload},
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return f"sha256:{hashlib.sha256(canonical).hexdigest()}"


def verify_anti_toctou(
    tool: str,
    payload: dict[str, Any],
    provided_digest: str | None,
) -> str:
    """Verify X-Approval-Digest matches current payload; fail closed with 409."""
    expected = compute_digest(tool, payload)
    if provided_digest is None or not provided_digest.strip():
        return expected

    candidate = provided_digest.strip()
    if not hmac.compare_digest(candidate, expected):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="DIGEST_MISMATCH_ANTI_TOCTOU",
        )
    return expected


def scan_secrets(value: Any) -> None:
    """Recursively scan payloads for credentials or private keys; fail with 403."""
    if isinstance(value, str):
        for pattern in SECRET_PATTERNS:
            if pattern.search(value):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="SECRET_DETECTED_IN_PAYLOAD",
                )
    elif isinstance(value, dict):
        for k, v in value.items():
            if str(k).lower() in SENSITIVE_KEYS and isinstance(v, str) and len(v.strip()) >= 8:
                # Allow benign query column names like "email" in SELECT lists; block embedded tokens.
                if re.search(r"(?:sk-|ghp_|xox[baprs]-|AIza)", v):
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="SECRET_DETECTED_IN_PAYLOAD",
                    )
            scan_secrets(v)
    elif isinstance(value, (list, tuple)):
        for item in value:
            scan_secrets(item)


def guard_sql(
    query: str,
    *,
    max_limit: int = 500,
    default_limit: int = 100,
) -> str:
    """Enforce read-only SQL (SELECT/CTE), block multi-statement SQL, and clamp LIMIT."""
    cleaned = query.strip().rstrip(";").strip()
    if not cleaned or ";" in cleaned:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="INVALID_OR_MULTI_STATEMENT_SQL",
        )

    if FORBIDDEN_SQL_PATTERN.search(cleaned):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="FORBIDDEN_SQL_STATEMENT",
        )

    upper = cleaned.lstrip().upper()
    if not (upper.startswith("SELECT ") or upper.startswith("WITH ")):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="NON_READ_ONLY_SQL",
        )

    match = LIMIT_PATTERN.search(cleaned)
    if match:
        requested = int(match.group(1))
        clamped = min(max(requested, 1), max_limit)
        return LIMIT_PATTERN.sub(f"LIMIT {clamped}", cleaned, count=1)

    return f"{cleaned} LIMIT {default_limit}"


def guard_branch(branch: str) -> str:
    """Reject direct PR/push operations targeting protected trunk branches."""
    normalized = branch.strip()
    if not normalized:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="MISSING_TARGET_BRANCH",
        )
    leaf = normalized.removeprefix("refs/heads/").lower()
    if leaf in PROTECTED_BRANCHES:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="DIRECT_MAIN_BRANCH_FORBIDDEN",
        )
    return normalized


def mask_pii(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Redact sensitive columns and inline email addresses from query result rows."""
    masked_rows: list[dict[str, Any]] = []
    for row in rows:
        masked: dict[str, Any] = {}
        for key, value in row.items():
            if key.lower() in SENSITIVE_KEYS:
                masked[key] = "***REDACTED***"
            elif isinstance(value, str):
                masked[key] = EMAIL_PATTERN.sub("***REDACTED***", value)
            else:
                masked[key] = value
        masked_rows.append(masked)
    return masked_rows
