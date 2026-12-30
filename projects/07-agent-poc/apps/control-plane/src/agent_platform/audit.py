from __future__ import annotations

import hashlib
import json
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

GENESIS_HASH = "0" * 64
DEFAULT_AUDIT_PATH = Path(os.getenv("AUDIT_LOG_PATH", "/var/lib/agent-poc/audit.jsonl"))


def _canonical_json(payload: dict[str, Any]) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _read_last_entry_hash(path: Path) -> str:
    if not path.exists() or path.stat().st_size == 0:
        return GENESIS_HASH

    last_line = ""
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            stripped = line.strip()
            if stripped:
                last_line = stripped

    if not last_line:
        return GENESIS_HASH

    record = json.loads(last_line)
    entry_hash = record.get("entry_hash")
    return str(entry_hash) if isinstance(entry_hash, str) and entry_hash else GENESIS_HASH


def append_audit_event(
    *,
    role: str,
    tenant_id: str,
    tool: str,
    decision: str,
    reason: str,
    digest: str,
    trace_id: str | None = None,
    extra: dict[str, Any] | None = None,
    audit_path: Path | None = None,
) -> dict[str, Any]:
    """Append a SHA-256 chain-linked WORM audit record using O_APPEND."""
    target = audit_path or DEFAULT_AUDIT_PATH
    target.parent.mkdir(parents=True, exist_ok=True)

    prev_hash = _read_last_entry_hash(target)
    record: dict[str, Any] = {
        "timestamp": datetime.now(UTC).isoformat(),
        "trace_id": trace_id or str(uuid4()),
        "role": role,
        "tenant_id": tenant_id,
        "tool": tool,
        "decision": decision,
        "reason": reason,
        "digest": digest,
        "prev_hash": prev_hash,
    }
    if extra:
        record["extra"] = extra

    material = f"{prev_hash}:{_canonical_json(record)}".encode()
    record["entry_hash"] = hashlib.sha256(material).hexdigest()

    line = f"{_canonical_json(record)}\n".encode()
    flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND
    fd = os.open(target, flags, 0o640)
    try:
        view = memoryview(line)
        written = 0
        while written < len(line):
            written += os.write(fd, view[written:])
    finally:
        os.close(fd)

    return record


def verify_audit_chain(audit_path: Path) -> tuple[bool, str]:
    """Verify prev_hash linkage and SHA-256 entry_hash integrity across an audit file."""
    if not audit_path.exists():
        return True, "EMPTY_CHAIN"

    expected_prev = GENESIS_HASH
    with audit_path.open("r", encoding="utf-8") as handle:
        for line_no, raw_line in enumerate(handle, start=1):
            line = raw_line.strip()
            if not line:
                continue

            record = json.loads(line)
            stored_hash = record.pop("entry_hash", None)
            if not isinstance(stored_hash, str):
                return False, f"MISSING_ENTRY_HASH_AT_LINE_{line_no}"

            if record.get("prev_hash") != expected_prev:
                return False, f"BROKEN_PREV_HASH_AT_LINE_{line_no}"

            material = f"{expected_prev}:{_canonical_json(record)}".encode()
            computed_hash = hashlib.sha256(material).hexdigest()
            if computed_hash != stored_hash:
                return False, f"HASH_MISMATCH_AT_LINE_{line_no}"

            expected_prev = stored_hash

    return True, "CHAIN_VALID"


def read_recent_audit_events(
    audit_path: Path | None = None,
    *,
    limit: int = 20,
) -> dict[str, Any]:
    """Verify the SHA-256 WORM chain and return the most recent entries (newest first)."""
    target = audit_path or DEFAULT_AUDIT_PATH
    clamped_limit = min(max(limit, 1), 200)
    chain_valid, chain_status = verify_audit_chain(target)

    if not target.exists() or target.stat().st_size == 0:
        return {
            "chain_valid": True,
            "chain_status": "EMPTY_CHAIN",
            "total_entries": 0,
            "entries": [],
        }

    records: list[dict[str, Any]] = []
    with target.open("r", encoding="utf-8") as handle:
        for raw_line in handle:
            line = raw_line.strip()
            if line:
                records.append(json.loads(line))

    recent = list(reversed(records[-clamped_limit:]))
    return {
        "chain_valid": chain_valid,
        "chain_status": chain_status,
        "total_entries": len(records),
        "entries": recent,
    }
