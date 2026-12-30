import hashlib, json, uuid
from datetime import datetime, timezone
from fastapi import HTTPException
from agent_platform.modules.audit import repo


def sha(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

def log(ref, team, actor, step, status="ok", **details):
    past = repo.all_events()
    e = {"seq": len(past) + 1, "at": datetime.now(timezone.utc).isoformat(), "ref": ref,
         "team": team, "actor": actor, "step": step, "status": status, "details": details,
         "prev": past[-1]["hash"] if past else "GENESIS"}
    e["hash"] = sha(e)
    repo.add(e)


def deny(code, reason, ref=None, team="*", actor="anonyme"):
    log(ref or "req-" + uuid.uuid4().hex[:8], team, actor, "Refus", "denied", code=code, motif=reason)
    raise HTTPException(code, reason)

def verify():
    past, prev = repo.all_events(), "GENESIS"
    for e in past:
        if e["prev"] != prev or sha({k: v for k, v in e.items() if k != "hash"}) != e["hash"]:
            return {"valid": False, "broken_at": e["seq"]}
        prev = e["hash"]
    return {"valid": True, "events": len(past), "last_hash": prev}
