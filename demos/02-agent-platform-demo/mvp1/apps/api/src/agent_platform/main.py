"""MVP1 local. Un seul processus uvicorn ; identités de démonstration."""
import asyncio, json
from pathlib import Path
from fastapi import Depends, FastAPI
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
from agent_platform import db
from agent_platform.modules.approvals import service as approvals
from agent_platform.modules.audit import service as audit
from agent_platform.modules.executions import service as runs
from agent_platform.modules.identity import service as identity

app = FastAPI(title="Agent Platform MVP1")
PORTAL = Path(__file__).parents[3] / "portal" / "index.html"
who = Depends(identity.current_user)


class Invoke(BaseModel):
    repo: str
    request: str


class Approve(BaseModel):
    digest: str


@app.get("/")
def portal():
    return FileResponse(PORTAL)


@app.get("/demo/tokens")
def tokens():
    return {u: identity.token(u) for u in identity.USERS}


@app.get("/agents")
async def agents(u=who):
    return [runs.AGENT]


@app.post("/executions")
async def invoke(body: Invoke, u=who):
    return runs.invoke(u[0], u[1], body.repo, body.request)


@app.get("/executions/{run_id}")
async def read(run_id: str, u=who):
    return runs.get_run(run_id, u[0], u[1])


@app.post("/executions/{run_id}/mutate-patch")
async def mutate(run_id: str, u=who):
    return runs.mutate(u[0], u[1], run_id)


@app.post("/executions/{run_id}/approve")
async def approve(run_id: str, body: Approve, u=who):
    return approvals.approve(*u, run_id, body.digest)


@app.get("/audit/verify")
async def verify(u=who):
    return audit.verify()


@app.get("/stream")
async def stream(token_: str = "", once: bool = False):
    team = identity.auth(token_)[1]

    async def gen():
        sent = 0
        while True:
            past = db.events()
            for e in past[sent:]:
                if e["team"] in (team, "*"):
                    yield f"data: {json.dumps(e)}\n\n"
            sent = len(past)
            if once:
                return
            yield ": ping\n\n"
            await asyncio.sleep(0.5)

    return StreamingResponse(gen(), media_type="text/event-stream")
