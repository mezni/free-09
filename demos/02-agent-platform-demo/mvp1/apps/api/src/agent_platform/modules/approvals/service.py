from agent_platform import db
from agent_platform.modules.audit.service import deny, log, sha
from agent_platform.modules.executions.service import get_run


def approve(user, team, role, run_id, digest):
    run = get_run(run_id, user, team)
    if user == run["owner"]:
        deny(403, "Séparation des tâches : auto-approbation interdite", run_id, team, user)
    if role != "architect":
        deny(403, "Rôle architect requis", run_id, team, user)
    if run["status"] != "WAITING_APPROVAL":
        deny(409, "Exécution déjà terminée", run_id, team, user)
    if digest != run["digest"] or digest != sha(run["content"]):
        deny(409, f"Digest périmé : reçu {digest[:12]}, attendu {run['digest'][:12]}", run_id, team, user)
    log(run_id, team, user, "Approbation", digest=digest)
    run["status"] = "PUBLISHED"
    db.save_run(run)
    log(run_id, team, "api", "Publication (simulée)", branche=run["content"]["branch"])
    return run
