from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from api.modules.policies.models import Policy


class PolicyRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_for_team(self, team_id: int, agent_id: int | None = None):
        """Return the agent-specific policy if any, otherwise the team policy."""
        stmt = select(Policy).where(Policy.team_id == team_id)
        if agent_id is not None:
            stmt = stmt.where(
                or_(Policy.agent_id == agent_id, Policy.agent_id.is_(None))
            )
            stmt = stmt.order_by(Policy.agent_id.is_(None), Policy.id)
        else:
            stmt = stmt.where(Policy.agent_id.is_(None)).order_by(Policy.id)

        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_by_id(self, policy_id: int):
        result = await self.db.execute(select(Policy).where(Policy.id == policy_id))
        return result.scalar_one_or_none()

    async def create(self, data: dict) -> Policy:
        policy = Policy(**data)
        self.db.add(policy)
        await self.db.commit()
        await self.db.refresh(policy)
        return policy
