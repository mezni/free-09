import uuid
from agent_platform import db
from agent_platform.modules.audit.service import deny, log, sha

REPOS = {"app-team": ["insurance-contracts"], "bi-team": ["insurance-reporting"]}
AGENT = {"name": "software-evolution-agent", "version": "1.2.0"}


def get_run(run_id, user, team):
    run = db.load_run(run_id)
    if not run or run["team"] != team:
        deny(403, "Exécution inaccessible pour cette équipe", team=team, actor=user)
    return run


def prepare(run, actor, patch):
    run["content"] = {"repo": run["repo"], "base": "a1b2c3d", "branch": "agent/" + run["id"],
                      "action": "publish", "patch": patch}
    run["digest"], run["status"] = sha(run["content"]), "WAITING_APPROVAL"
    db.save_run(run)
    log(run["id"], run["team"], actor, "Patch préparé", digest=run["digest"], **run["content"])
    log(run["id"], run["team"], "worker", "Tests (stub, simulés)", resultat="3/3 réussis")
    log(run["id"], run["team"], "api", "Attente d'approbation", "waiting", approbateur="architect, autre que le demandeur")

def invoke(user, team, repo, request):
    run_id = "exec-" + uuid.uuid4().hex[:8]
    log(run_id, team, user, "Demande reçue", texte=request, repo=repo)
    log(run_id, team, "api", "Agent sélectionné", **AGENT)
    if repo not in REPOS[team]:
        deny(403, "Dépôt hors périmètre", run_id, team, user)
    log(run_id, team, "policy", "Contrôle de politique", decision="autorisé", repo=repo)
    run = {"id": run_id, "team": team, "owner": user, "repo": repo}
    prepare(run, "agent (stub)", "+ def renouveler(contrat):\n+     contrat.echeance += UN_AN")
    return run


def mutate(user, team, run_id):
    run = get_run(run_id, user, team)
    if run["status"] != "WAITING_APPROVAL":
        deny(409, "Exécution déjà terminée", run_id, team, user)
    log(run_id, team, user, "Patch modifié (simulation)", "warning", ancien_digest=run["digest"])
    prepare(run, user, run["content"]["patch"] + "\n+     contrat.prime *= 1.5")
    return run
