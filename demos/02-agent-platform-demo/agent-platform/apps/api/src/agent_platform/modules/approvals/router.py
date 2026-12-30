from fastapi import APIRouter, Depends
from agent_platform.modules.approvals import service
from agent_platform.modules.approvals.models import Approve, Review
from agent_platform.modules.identity.service import current_user

router = APIRouter()


@router.post("/changes/{run_id}/review")
async def review(run_id: str, r: Review, u=Depends(current_user)):
    return service.review(u, run_id, r)


@router.post("/changes/{run_id}/approve")
async def approve(run_id: str, a: Approve, u=Depends(current_user)):
    return service.approve(u, run_id, a.digest)
