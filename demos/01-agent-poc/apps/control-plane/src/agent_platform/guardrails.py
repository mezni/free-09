import hashlib
import json
import re
from pathlib import Path
from typing import Any
import yaml

RULES_PATH = Path("/app/config/guardrails/runtime-rules.yaml")

SECRET_PATTERNS = [
    re.compile(r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*['\"][^'\"]+['\"]"),
    re.compile(r"ghp_[A-Za-z0-9]{36}"),
]

BLOCKED_SQL = re.compile(
    r"\b(DROP|DELETE|UPDATE|INSERT|ALTER|TRUNCATE|GRANT|REVOKE)\b",
    re.IGNORECASE,
)


def load_rules() -> dict[str, Any]:
    if RULES_PATH.exists():
        return yaml.safe_load(RULES_PATH.read_text(encoding="utf-8")) or {}
    return {"default_policy": "deny"}


def compute_digest(tool: str, payload: dict[str, Any]) -> str:
    canonical = json.dumps(
        {"tool": tool, "payload": payload}, sort_keys=True, separators=(",", ":")
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def verify_anti_toctou(tool: str, payload: dict[str, Any], provided_digest: str | None) -> None:
    if not provided_digest:
        return
    expected = compute_digest(tool, payload)
    if provided_digest != expected:
        raise PermissionError("DIGEST_MISMATCH_ANTI_TOCTOU")


def scan_secrets(value: Any) -> None:
    text = json.dumps(value, ensure_ascii=False)
    for pattern in SECRET_PATTERNS:
        if pattern.search(text):
            raise ValueError("SECRET_DETECTED")


def guard_sql(query: str, max_limit: int = 500, default_limit: int = 100) -> str:
    cleaned = query.strip().rstrip(";")
    if BLOCKED_SQL.search(cleaned):
        raise ValueError("FORBIDDEN_SQL_STATEMENT")
    if not re.match(r"(?is)^SELECT\b", cleaned):
        raise ValueError("READ_ONLY_SELECT_REQUIRED")

    match = re.search(r"(?i)\bLIMIT\s+(\d+)\b", cleaned)
    if not match:
        return f"{cleaned} LIMIT {default_limit}"
    limit_val = int(match.group(1))
    if limit_val > max_limit:
        return re.sub(r"(?i)\bLIMIT\s+\d+\b", f"LIMIT {max_limit}", cleaned)
    return cleaned


def mask_pii(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    masked_fields = {"email", "ssn", "phone", "credit_card"}
    out: list[dict[str, Any]] = []
    for row in rows:
        item = {}
        for k, v in row.items():
            item[k] = "***REDACTED***" if k.lower() in masked_fields else v
        out.append(item)
    return out
