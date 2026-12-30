from fastapi import APIRouter

from agent_platform.config import get_settings

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health_check() -> dict[str, str]:
    settings = get_settings()

    return {
        "status": "healthy",
        "service": "agent-platform-api",
        "version": settings.app_version,
    }
