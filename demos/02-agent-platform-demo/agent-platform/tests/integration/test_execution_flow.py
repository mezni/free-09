import os, sys, tempfile
tmp = tempfile.mkdtemp()
os.environ.update(DB_PATH=":memory:", REPOS_DIR=tmp + "/repos", CONFIG_PATH=tmp + "/config.json")
sys.path.insert(0, "apps/api/src")
from fastapi.testclient import TestClient
from agent_platform import publisher_client
from agent_platform.main import app
from agent_platform.modules.identity.service import token

c = TestClient(app)


def call(label, code, method, path, who, **kw):
    r = c.request(method, path, headers={"x-token": token(who)}, **kw)
    assert r.status_code == code, (label, r.status_code, r.text)
    print("OK", code, label)
    return r.json()


body = {"repo": "insurance-contracts", "path": "renewal.py", "content": "def renew():\n    pass\n", "request": "x"}
call("contexte", 200, "GET", "/context/insurance-contracts", "alice.dev")
call("équipe BI bloquée", 403, "POST", "/changes", "carol.bi", json=body)
call("chemin interdit", 403, "POST", "/changes", "alice.dev", json={**body, "path": "../x"})
run = call("proposition", 200, "POST", "/changes", "alice.dev", json=body)
url = f"/changes/{run['id']}"
call("sans revue", 409, "POST", url + "/approve", "bob.architect", json={"digest": run["digest"]})
call("revue", 200, "POST", url + "/review", "alice.dev", json={"approved": True, "comments": "ok"})
call("auto-approbation", 403, "POST", url + "/approve", "alice.dev", json={"digest": run["digest"]})
new = call("révision", 200, "POST", "/changes", "alice.dev", json={**body, "content": "def renew():\n    return 1\n", "run_id": run["id"]})
call("ancien digest", 409, "POST", url + "/approve", "bob.architect", json={"digest": run["digest"]})
call("nouvelle revue", 200, "POST", url + "/review", "alice.dev", json={"approved": True, "comments": "ok"})
done = call("publication", 200, "POST", url + "/approve", "bob.architect", json={"digest": new["digest"]})
import subprocess
ref = subprocess.check_output(["git", "rev-parse", "agent/" + run["id"]], cwd=tmp + "/repos/insurance-contracts.git", text=True)
assert ref.strip() == done["commit"]
assert "renewal.py" not in publisher_client.call("files", "insurance-contracts")
print("OK branche dans le dépôt bare, main intact")
cfg = call("lecture config", 200, "GET", "/admin/config", "root.admin")
cfg["teams"]["app-team"]["agents"] = ["review-agent"]
call("permission retirée", 200, "PUT", "/admin/config", "root.admin", json=cfg)
call("dev-agent refusé", 403, "POST", "/changes", "alice.dev", json=body)
assert call("audit", 200, "GET", "/audit/verify", "root.admin")["valid"]
