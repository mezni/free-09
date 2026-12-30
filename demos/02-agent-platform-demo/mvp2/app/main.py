import asyncio, difflib, hmac, json, os, re, secrets, uuid
from pathlib import Path, PurePosixPath
from fastapi import Depends, FastAPI, Header
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
from app import db, gitrepo
from app.audit import deny, log, sha, verify

ROOT = Path(__file__).parent.parent
CONFIG = Path(os.getenv("CONFIG_PATH", ROOT / "data/config.json"))
SECRET = secrets.token_bytes(32)
app = FastAPI(title="Agent Platform demo")


def config():
    return json.loads((CONFIG if CONFIG.exists() else ROOT / "config/teams.json").read_text())


def token(name):
    return name + ":" + hmac.new(SECRET, name.encode(), "sha256").hexdigest()


def auth(value):
    name = (value or "").partition(":")[0]
    cfg = config()
    if name not in cfg["users"] or not hmac.compare_digest((value or "").encode(), token(name).encode()):
        deny(401, "Identité absente ou invalide")
    u = cfg["users"][name]
    return {"name": name, **u, **cfg["teams"][u["team"]]}


def user(x_token: str = Header(None)):
    return auth(x_token)


def require(ok, u, reason, ref=None, code=403):
    if not ok:
        deny(code, reason, ref, u["team"], u["name"])


def get_run(u, run_id):
    run = db.load_run(run_id)
    require(run and run["team"] == u["team"], u, "Exécution inaccessible")
    return run


def knowledge(u):
    return {f"{d}/{f.name}": f.read_text(encoding="utf-8") for d in u["knowledge"] for f in sorted((ROOT / "knowledge" / d).glob("*.md"))}


class Change(BaseModel):
    repo: str
    path: str
    content: str
    request: str
    run_id: str | None = None


class Review(BaseModel):
    approved: bool
    comments: str


class Approve(BaseModel):
    digest: str


@app.get("/")
def portal():
    return FileResponse(ROOT / "portal.html")


@app.get("/demo/tokens")
def tokens():
    return {n: token(n) for n in config()["users"]}


@app.get("/context/{repo}")
async def context(repo: str, u=Depends(user)):
    require(repo in u["repos"], u, "Dépôt hors périmètre")
    docs = knowledge(u)
    log("ctx-" + uuid.uuid4().hex[:8], u["team"], u["name"], "Contexte consulté", repo=repo, sources=list(docs))
    return {"knowledge": docs, "files": {p: gitrepo.read(repo, p) for p in gitrepo.files(repo)}}


@app.post("/changes")
async def propose(c: Change, u=Depends(user)):
    run_id = c.run_id or "exec-" + uuid.uuid4().hex[:8]
    if c.run_id:
        old = get_run(u, run_id)
        require(old["owner"] == u["name"] and old["status"] != "PUBLISHED", u, "Révision interdite", run_id)
    log(run_id, u["team"], u["name"], "Demande reçue", texte=c.request, repo=c.repo)
    require("dev-agent" in u["agents"], u, "Agent dev-agent non autorisé", run_id)
    require(c.repo in u["repos"], u, "Dépôt hors périmètre", run_id)
    p = PurePosixPath(c.path)
    require(not p.is_absolute() and not {"..", ".git", ".github"} & set(p.parts), u, "Chemin interdit", run_id)
    content = {"repo": c.repo, "path": str(p), "content": c.content, "base": gitrepo.head(c.repo), "branch": "agent/" + run_id}
    diff = "\n".join(difflib.unified_diff(gitrepo.read(c.repo, str(p)).splitlines(), c.content.splitlines(), "avant", "après", lineterm=""))
    blocked = bool(re.search(r"(?i)(password|secret|api_key|token)\s*=\s*['\"]", c.content))
    run = {"id": run_id, "team": u["team"], "owner": u["name"], "content": content, "digest": sha(content),
           "diff": diff, "blocked": blocked, "review": None, "status": "WAITING_REVIEW"}
    db.save_run(run)
    log(run_id, u["team"], "dev-agent", "Changement proposé", digest=run["digest"], diff=diff, base=content["base"])
    log(run_id, u["team"], "policy", "Contrôle des secrets", "denied" if blocked else "ok", resultat="secret détecté" if blocked else "aucun motif détecté")
    return run


@app.get("/changes/{run_id}")
async def read_change(run_id: str, u=Depends(user)):
    return get_run(u, run_id)


@app.post("/changes/{run_id}/review")
async def review(run_id: str, r: Review, u=Depends(user)):
    run = get_run(u, run_id)
    require("review-agent" in u["agents"], u, "Agent review-agent non autorisé", run_id)
    require(run["status"] != "PUBLISHED", u, "Déjà publié", run_id, 409)
    run["review"], run["status"] = r.model_dump(), "WAITING_APPROVAL" if r.approved else "CHANGES_REQUESTED"
    db.save_run(run)
    log(run_id, u["team"], "review-agent", "Revue", "ok" if r.approved else "warning", avis=r.comments)
    return run


@app.post("/changes/{run_id}/approve")
async def approve(run_id: str, a: Approve, u=Depends(user)):
    run = get_run(u, run_id)
    require(u["name"] != run["owner"], u, "Séparation des tâches : auto-approbation interdite", run_id)
    require(u["role"] == "approver", u, "Rôle approver requis", run_id)
    require(run["content"]["repo"] in u["repos"], u, "Dépôt hors périmètre", run_id)
    require(a.digest == run["digest"] == sha(run["content"]), u, "Digest périmé", run_id, 409)
    require(run["status"] == "WAITING_APPROVAL" and not run["blocked"], u, "Revue favorable absente ou contrôle bloquant", run_id, 409)
    log(run_id, u["team"], u["name"], "Approbation", digest=a.digest)
    c = run["content"]
    run["commit"] = gitrepo.publish(c["repo"], c["base"], c["branch"], c["path"], c["content"], f"{run_id} approuvé par {u['name']}")
    run["status"] = "PUBLISHED"
    db.save_run(run)
    log(run_id, u["team"], "publisher", "Branche poussée", branche=c["branch"], commit=run["commit"])
    return run


@app.get("/admin/config")
async def get_config(u=Depends(user)):
    require(u["role"] == "admin", u, "Rôle admin requis")
    return config()


@app.put("/admin/config")
async def put_config(new: dict, u=Depends(user)):
    require(u["role"] == "admin", u, "Rôle admin requis")
    teams, users = new.get("teams"), new.get("users")
    valid = isinstance(teams, dict) and isinstance(users, dict) and u["name"] in users and users[u["name"]].get("role") == "admin" \
        and all(x.get("team") in teams and "role" in x for x in users.values()) \
        and all(all(isinstance(t.get(k), list) for k in ("repos", "agents", "knowledge")) for t in teams.values())
    require(valid, u, "Configuration invalide", code=422)
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    CONFIG.write_text(json.dumps(new, indent=2))
    log("cfg-" + uuid.uuid4().hex[:8], u["team"], u["name"], "Configuration modifiée", digest=sha(new))
    return new


@app.get("/audit/verify")
async def audit_verify(u=Depends(user)):
    return verify()


@app.get("/stream")
async def stream(token_: str = "", once: bool = False):
    u = auth(token_)

    async def gen():
        sent = 0
        while True:
            past = db.events()
            for e in past[sent:]:
                if u["role"] == "admin" or e["team"] in (u["team"], "*"):
                    yield f"data: {json.dumps(e)}\n\n"
            sent = len(past)
            if once:
                return
            yield ": ping\n\n"
            await asyncio.sleep(0.5)

    return StreamingResponse(gen(), media_type="text/event-stream")
