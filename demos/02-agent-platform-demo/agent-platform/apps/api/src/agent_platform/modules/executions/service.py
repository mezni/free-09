import difflib, uuid
from pathlib import PurePosixPath
from agent_platform import publisher_client
from agent_platform.modules.audit.service import log, sha
from agent_platform.modules.executions import repo
from agent_platform.modules.policies.service import has_secret, require, safe_path


def get(u, run_id):
    run = repo.load(run_id)
    require(run and run["team"] == u["team"], u, "Exécution inaccessible")
    return run


def propose(u, c):
    run_id = c.run_id or "exec-" + uuid.uuid4().hex[:8]
    if c.run_id:
        old = get(u, run_id)
        require(old["owner"] == u["name"] and old["status"] != "PUBLISHED", u, "Révision interdite", run_id)
    log(run_id, u["team"], u["name"], "Demande reçue", texte=c.request, repo=c.repo)
    require("dev-agent" in u["agents"], u, "Agent dev-agent non autorisé", run_id)
    require(c.repo in u["repos"], u, "Dépôt hors périmètre", run_id)
    require(safe_path(c.path), u, "Chemin interdit", run_id)
    path = str(PurePosixPath(c.path))
    content = {"repo": c.repo, "path": path, "content": c.content,
               "base": publisher_client.call("head", c.repo), "branch": "agent/" + run_id}
    before = publisher_client.call("read", c.repo, path)
    diff = "\n".join(difflib.unified_diff(before.splitlines(), c.content.splitlines(), "avant", "après", lineterm=""))
    blocked = has_secret(c.content)
    run = {"id": run_id, "team": u["team"], "owner": u["name"], "content": content, "digest": sha(content),
           "diff": diff, "blocked": blocked, "review": None, "status": "WAITING_REVIEW"}
    repo.save(run)
    log(run_id, u["team"], "dev-agent", "Changement proposé", digest=run["digest"], diff=diff, base=content["base"])
    log(run_id, u["team"], "policy", "Contrôle des secrets", "denied" if blocked else "ok",
        resultat="secret détecté" if blocked else "aucun motif détecté")
    return run
