from fastapi import APIRouter, Depends
from agent_platform.modules.audit import service
from agent_platform.modules.identity.service import current_user

router = APIRouter()


@router.get("/audit/verify")
async def verify(u=Depends(current_user)):
    return service.verify()
