from fastapi import APIRouter

from agent_platform.api.routes.executions import router as executions_router
from agent_platform.api.routes.health import router as health_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(health_router)
api_router.include_router(executions_router)
