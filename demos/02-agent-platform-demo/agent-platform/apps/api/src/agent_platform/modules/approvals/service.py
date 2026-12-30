from agent_platform import publisher_client
from agent_platform.modules.audit.service import log, sha
from agent_platform.modules.executions import repo, service as executions
from agent_platform.modules.policies.service import require


def review(u, run_id, r):
    run = executions.get(u, run_id)
    require("review-agent" in u["agents"], u, "Agent review-agent non autorisé", run_id)
    require(run["status"] != "PUBLISHED", u, "Déjà publié", run_id, 409)
    run["review"], run["status"] = r.model_dump(), "WAITING_APPROVAL" if r.approved else "CHANGES_REQUESTED"
    repo.save(run)
    log(run_id, u["team"], "review-agent", "Revue", "ok" if r.approved else "warning", avis=r.comments)
    return run


def approve(u, run_id, digest):
    run = executions.get(u, run_id)
    c = run["content"]
    require(u["name"] != run["owner"], u, "Séparation des tâches : auto-approbation interdite", run_id)
    require(u["role"] == "approver", u, "Rôle approver requis", run_id)
    require(c["repo"] in u["repos"], u, "Dépôt hors périmètre", run_id)
    require(digest == run["digest"] == sha(c), u, "Digest périmé", run_id, 409)
    require(run["status"] == "WAITING_APPROVAL" and not run["blocked"], u,
            "Revue favorable absente ou contrôle bloquant", run_id, 409)
    log(run_id, u["team"], u["name"], "Approbation", digest=digest)
    run["commit"] = publisher_client.call("publish", c["repo"], c["base"], c["branch"], c["path"], c["content"],
                                          f"{run_id} approuvé par {u['name']}")
    run["status"] = "PUBLISHED"
    repo.save(run)
    log(run_id, u["team"], "publisher", "Branche poussée", branche=c["branch"], commit=run["commit"])
    return run
