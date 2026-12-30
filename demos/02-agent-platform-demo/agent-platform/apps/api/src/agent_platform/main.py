from fastapi import FastAPI
from fastapi.responses import FileResponse
from agent_platform import settings
from agent_platform.modules.approvals.router import router as approvals
from agent_platform.modules.audit.router import router as audit
from agent_platform.modules.executions.router import router as executions
from agent_platform.modules.identity.router import router as identity
from agent_platform.modules.knowledge.router import router as knowledge
from agent_platform.modules.teams.router import router as teams

app = FastAPI(title="Agent Platform demo")
for router in (identity, teams, knowledge, executions, approvals, audit):
    app.include_router(router)


@app.get("/")
def portal():
    return FileResponse(settings.PORTAL)
