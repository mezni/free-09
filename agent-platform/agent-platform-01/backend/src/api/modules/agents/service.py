from api.modules.agents.repo import AgentRepository


class AgentService:
    def __init__(self, repo: AgentRepository):
        self.repo = repo

    async def create_agent(self, team_id: int, data: dict):
        if not data["name"].strip():
            raise ValueError("Agent name is required")

        if not data["instructions"].strip():
            raise ValueError("Instructions are required")

        return await self.repo.create(team_id, data)

    async def get_agent(self, agent_id: int, team_id: int):
        agent = await self.repo.get_by_id(agent_id)

        if not agent or agent.team_id != team_id:
            raise PermissionError("Agent not found")

        return agent

    async def list_agents(self, team_id: int):
        return await self.repo.list_by_team(team_id)

    async def get_agent_version(
        self,
        agent_id: int,
        version: int,
        team_id: int,
    ):
        await self.get_agent(agent_id, team_id)

        result = await self.repo.get_version(agent_id, version)

        if not result:
            raise ValueError("Agent version not found")

        return result
