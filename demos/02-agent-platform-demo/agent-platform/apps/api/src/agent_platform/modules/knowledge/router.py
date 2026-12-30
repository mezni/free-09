from fastapi import APIRouter, Depends
from agent_platform.modules.identity.service import current_user
from agent_platform.modules.knowledge import service

router = APIRouter()


@router.get("/context/{repo}")
async def context(repo: str, u=Depends(current_user)):
    return service.context(u, repo)
