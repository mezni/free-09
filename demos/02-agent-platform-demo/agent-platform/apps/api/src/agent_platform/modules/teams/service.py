import uuid
from agent_platform.modules.audit.service import log, sha
from agent_platform.modules.policies.service import require
from agent_platform.modules.teams import repo


def get(u):
    require(u["role"] == "admin", u, "Rôle admin requis")
    return repo.load()


def update(u, new):
    require(u["role"] == "admin", u, "Rôle admin requis")
    teams, users = new.get("teams"), new.get("users")
    valid = isinstance(teams, dict) and isinstance(users, dict) and u["name"] in users \
        and users[u["name"]].get("role") == "admin" \
        and all(x.get("team") in teams and "role" in x for x in users.values()) \
        and all(isinstance(t.get(k), list) for t in teams.values() for k in ("repos", "agents", "knowledge"))
    require(valid, u, "Configuration invalide", code=422)
    repo.save(new)
    log("cfg-" + uuid.uuid4().hex[:8], u["team"], u["name"], "Configuration modifiée", digest=sha(new))
    return new
