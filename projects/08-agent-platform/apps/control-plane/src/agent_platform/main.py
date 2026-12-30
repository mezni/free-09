from fastapi import FastAPI

from agent_platform.config import get_settings

settings = get_settings()

app = FastAPI(
    title="Agent Platform Control Plane",
    version="0.1.0",
    description="Governed Agent Lifecycle & Execution platform.",
)


@app.get("/health", tags=["operations"])
async def health() -> dict[str, str]:
    return {
        "status": "ok",
        "service": settings.app_name,
        "environment": settings.app_env,
    }
