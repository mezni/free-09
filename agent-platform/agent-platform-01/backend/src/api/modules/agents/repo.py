from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.modules.agents.models import Agent, AgentVersion


class AgentRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, team_id: int, data: dict):
        agent = Agent(
            team_id=team_id,
            name=data["name"],
            description=data.get("description"),
        )

        self.db.add(agent)
        await self.db.flush()

        version = AgentVersion(
            agent_id=agent.id,
            version=1,
            instructions=data["instructions"],
            model=data["model"],
            allowed_tools=data["allowed_tools"],
        )

        self.db.add(version)

        await self.db.commit()
        await self.db.refresh(agent)

        return agent

    async def get_by_id(self, agent_id: int):
        result = await self.db.execute(select(Agent).where(Agent.id == agent_id))
        return result.scalar_one_or_none()

    async def list_by_team(self, team_id: int):
        result = await self.db.execute(select(Agent).where(Agent.team_id == team_id))
        return result.scalars().all()

    async def get_version(self, agent_id: int, version: int):
        result = await self.db.execute(
            select(AgentVersion).where(
                AgentVersion.agent_id == agent_id,
                AgentVersion.version == version,
            )
        )
        return result.scalar_one_or_none()
