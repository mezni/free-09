from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from agent_platform.modules.executions import events, service
from agent_platform.modules.executions.models import Change
from agent_platform.modules.identity.service import authenticate, current_user

router = APIRouter()


@router.post("/changes")
async def propose(c: Change, u=Depends(current_user)):
    return service.propose(u, c)


@router.get("/changes/{run_id}")
async def read(run_id: str, u=Depends(current_user)):
    return service.get(u, run_id)


@router.get("/stream")
async def stream(token_: str = "", once: bool = False):
    return StreamingResponse(events.stream(authenticate(token_), once), media_type="text/event-stream")
