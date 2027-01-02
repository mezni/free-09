from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.core.config import settings
from api.core.database import Base, engine
from api.core.logging import configure_logging
from api.modules.agents.router import router as agents_router
from api.modules.executions.router import router as executions_router
from api.modules.identity.router import router as identity_router
from api.modules.integrations.router import router as github_router
from api.modules.teams.router import router as teams_router

configure_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(identity_router)
app.include_router(teams_router)
app.include_router(agents_router)
app.include_router(github_router)
app.include_router(executions_router)


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "backend",
    }
