from fastapi import APIRouter, Depends
from agent_platform.modules.identity.service import current_user
from agent_platform.modules.teams import service

router = APIRouter()


@router.get("/admin/config")
async def get_config(u=Depends(current_user)):
    return service.get(u)


@router.put("/admin/config")
async def put_config(new: dict, u=Depends(current_user)):
    return service.update(u, new)
