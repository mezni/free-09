from agent_platform.modules.agents.repository import AgentRegistryRepository
from agent_platform.modules.agents.schemas import AgentManifest
from agent_platform.modules.teams.repository import TeamsConfigRepository


class AgentRegistryService:
    def __init__(
        self, repository: AgentRegistryRepository, teams_repository: TeamsConfigRepository
    ):
        self.repository = repository
        self.teams_repository = teams_repository

    def list_agents(self) -> list[AgentManifest]:
        return self.repository.list()

    def get_agent(self, agent_id: str) -> AgentManifest | None:
        return self.repository.get(agent_id)

    def list_team_agents(self, team_id: str) -> list[AgentManifest] | None:
        teams = self.teams_repository.load()
        team = teams.teams.get(team_id)
        if team is None:
            return None
        agents = {agent.id: agent for agent in self.repository.list()}
        return [agents[agent_id] for agent_id in team.agents]
