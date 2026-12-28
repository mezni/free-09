import hashlib
import json
import os
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_AUDIT_PATH = Path(os.getenv("AUDIT_LOG_PATH", "/var/lib/agent-poc/audit.jsonl"))
_LOCK = threading.Lock()


def _last_hash(path: Path) -> str:
    if not path.exists():
        return "GENESIS"
    last_line = ""
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            stripped = line.strip()
            if stripped:
                last_line = stripped
    if not last_line:
        return "GENESIS"
    try:
        return str(json.loads(last_line).get("entry_hash", "GENESIS"))
    except json.JSONDecodeError:
        return "GENESIS"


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
    audit_path: Path = DEFAULT_AUDIT_PATH,
) -> dict[str, Any]:
    with _LOCK:
        audit_path.parent.mkdir(parents=True, exist_ok=True)
        prev_hash = _last_hash(audit_path)
        event_trace_id = trace_id or uuid.uuid4().hex
        record: dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "trace_id": event_trace_id,
            "actor": {"role": role, "tenant_id": tenant_id},
            "tool": tool,
            "decision": decision,
            "reason": reason,
            "payload_digest": digest,
            "prev_hash": prev_hash,
            "extra": extra or {},
        }
        canonical = json.dumps(record, sort_keys=True, separators=(",", ":")).encode("utf-8")
        record["entry_hash"] = hashlib.sha256(canonical).hexdigest()

        # O_APPEND garantit l'écriture en fin de fichier côté OS
        fd = os.open(audit_path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o640)
        try:
            os.write(fd, (json.dumps(record, ensure_ascii=False) + "\n").encode("utf-8"))
        finally:
            os.close(fd)
        return record
