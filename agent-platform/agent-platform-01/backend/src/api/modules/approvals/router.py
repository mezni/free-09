"""Approval API endpoints for human review of sensitive tool actions."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from api.core.database import get_db
from api.modules.approvals.repo import ApprovalRepository
from api.modules.approvals.service import (
    ApprovalAlreadyProcessed,
    ApprovalError,
    ApprovalExpired,
    ApprovalService,
)
from api.modules.teams.router import get_current_user_id

router = APIRouter(prefix="/approvals", tags=["Approvals"])


def get_service(db: AsyncSession = Depends(get_db)):
    return ApprovalService(ApprovalRepository(db))


def _serialize(approval):
    return {
        "id": approval.id,
        "execution_id": approval.execution_id,
        "team_id": approval.team_id,
        "tool_name": approval.tool_name,
        "arguments": approval.arguments,
        "status": approval.status.value,
        "requested_by": approval.requested_by,
        "reviewed_by": approval.reviewed_by,
        "expires_at": approval.expires_at.isoformat(),
    }


async def _get_visible_approval(
    approval_id: int, user_id: int, service, *, require_reviewer: bool = False
):
    approval = await service.get_approval(approval_id)
    if approval is None:
        raise HTTPException(404, "Approval not found")

    authorize = (
        service.authorize_reviewer if require_reviewer else service.authorize_viewer
    )
    try:
        await authorize(approval, user_id)
    except PermissionError as exc:
        raise HTTPException(403, str(exc)) from exc

    return approval


@router.get("/")
async def list_approvals(
    user_id: int = Depends(get_current_user_id),
    service: ApprovalService = Depends(get_service),
):
    approvals = await service.list_approvals(user_id)
    return [_serialize(approval) for approval in approvals]


@router.get("/{approval_id}")
async def get_approval(
    approval_id: int,
    user_id: int = Depends(get_current_user_id),
    service: ApprovalService = Depends(get_service),
):
    approval = await _get_visible_approval(approval_id, user_id, service)
    return _serialize(approval)


@router.post("/{approval_id}/approve")
async def approve(
    approval_id: int,
    user_id: int = Depends(get_current_user_id),
    service: ApprovalService = Depends(get_service),
):
    approval = await _get_visible_approval(approval_id, user_id, service)
    try:
        updated = await service.approve(approval, user_id)
    except (ApprovalAlreadyProcessed, ApprovalExpired, ApprovalError) as exc:
        raise HTTPException(409, str(exc)) from exc

    return _serialize(updated)


@router.post("/{approval_id}/reject")
async def reject(
    approval_id: int,
    user_id: int = Depends(get_current_user_id),
    service: ApprovalService = Depends(get_service),
):
    approval = await _get_visible_approval(approval_id, user_id, service)
    try:
        updated = await service.reject(approval, user_id)
    except (ApprovalAlreadyProcessed, ApprovalExpired, ApprovalError) as exc:
        raise HTTPException(409, str(exc)) from exc

    return _serialize(updated)
