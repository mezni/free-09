"""Transactional repository for approval requests."""

from datetime import UTC, datetime

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from api.modules.approvals.models import Approval, ApprovalStatus
from api.modules.teams.models import TeamMember


class ApprovalRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, approval: Approval) -> Approval:
        """Persist an approval in a single transaction."""
        self.db.add(approval)
        await self.db.commit()
        await self.db.refresh(approval)
        return approval

    async def get_by_id(self, approval_id: int) -> Approval | None:
        result = await self.db.execute(
            select(Approval).where(Approval.id == approval_id)
        )
        return result.scalar_one_or_none()

    async def list_for_user(self, user_id: int) -> list[Approval]:
        result = await self.db.execute(
            select(Approval)
            .join(TeamMember, TeamMember.team_id == Approval.team_id)
            .where(TeamMember.user_id == user_id)
            .order_by(Approval.id)
        )
        return list(result.scalars().all())

    async def get_for_execution(
        self, execution_id: int, tool_name: str | None = None
    ) -> Approval | None:
        stmt = select(Approval).where(Approval.execution_id == execution_id)
        if tool_name is not None:
            stmt = stmt.where(Approval.tool_name == tool_name)
        stmt = stmt.order_by(Approval.id.desc())
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def transition(
        self,
        approval_id: int,
        *,
        expected_status: ApprovalStatus,
        new_status: ApprovalStatus,
        reviewer_id: int,
        now: datetime | None = None,
    ) -> Approval | None:
        """Atomically transition a non-expired approval; returns None on conflict."""
        decided_at = now or datetime.now(UTC)
        stmt = (
            update(Approval)
            .where(
                Approval.id == approval_id,
                Approval.status == expected_status,
                Approval.expires_at > decided_at,
            )
            .values(
                status=new_status,
                reviewed_by=reviewer_id,
                decided_at=decided_at,
            )
        )
        result = await self.db.execute(stmt)
        await self.db.commit()
        if result.rowcount != 1:
            return None
        return await self.get_by_id(approval_id)
