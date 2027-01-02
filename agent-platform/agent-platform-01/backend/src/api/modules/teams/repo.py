from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.modules.teams.models import Team, TeamMember


class TeamRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, name: str, user_id: int):
        team = Team(name=name)

        self.db.add(team)
        await self.db.flush()

        member = TeamMember(
            team_id=team.id,
            user_id=user_id,
            role="owner",
        )

        self.db.add(member)

        await self.db.commit()
        await self.db.refresh(team)

        return team

    async def get_by_id(self, team_id: int):
        result = await self.db.execute(select(Team).where(Team.id == team_id))
        return result.scalar_one_or_none()

    async def get_user_teams(self, user_id: int):
        result = await self.db.execute(
            select(Team).join(TeamMember).where(TeamMember.user_id == user_id)
        )

        return result.scalars().all()

    async def is_member(self, team_id: int, user_id: int):
        result = await self.db.execute(
            select(TeamMember).where(
                TeamMember.team_id == team_id,
                TeamMember.user_id == user_id,
            )
        )

        return result.scalar_one_or_none()
