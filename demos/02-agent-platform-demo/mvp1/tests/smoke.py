from fastapi.testclient import TestClient
import os, sys
os.environ["DB_PATH"] = ":memory:"
sys.path.insert(0, "apps/api/src")
from agent_platform import db
from agent_platform.main import app
from agent_platform.modules.identity import service as identity

c = TestClient(app)
alice, bob, carol = ({"x-token": identity.token(u)} for u in identity.USERS)
ask = {"repo": "insurance-contracts", "request": "Renouvellement"}

def check(label, response, code):
    assert response.status_code == code, (label, response.status_code, response.text)
    print("OK", code, label)
    return response.json()

check("sans identité", c.post("/executions", json=ask), 401)
check("hors périmètre", c.post("/executions", json={**ask, "repo": "insurance-reporting"}, headers=alice), 403)
run = check("demande", c.post("/executions", json=ask, headers=alice), 200)
url, old = f"/executions/{run['id']}", {"digest": run["digest"]}
check("auto-approbation", c.post(url + "/approve", json=old, headers=alice), 403)
check("autre équipe", c.get(url, headers=carol), 403)
new = check("patch modifié", c.post(url + "/mutate-patch", headers=alice), 200)
check("ancien digest", c.post(url + "/approve", json=old, headers=bob), 409)
check("approbation", c.post(url + "/approve", json={"digest": new["digest"]}, headers=bob), 200)
check("double approbation", c.post(url + "/approve", json={"digest": new["digest"]}, headers=bob), 409)
assert check("audit", c.get("/audit/verify", headers=bob), 200)["valid"]
assert "Refus" in c.get("/stream", params={"token_": identity.token("bob.architect"), "once": True}).text
with db.db:
    db.db.execute("UPDATE events SET body=replace(body, 'alice.dev', 'pirate')")
assert not check("altération détectée", c.get("/audit/verify", headers=bob), 200)["valid"]
