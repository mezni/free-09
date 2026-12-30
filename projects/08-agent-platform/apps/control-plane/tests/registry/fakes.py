from agent_platform.registry.application.ports import AgentRepository
from agent_platform.registry.domain.agent import Agent
from agent_platform.registry.domain.identity import AgentId


class InMemoryAgentRepository(AgentRepository):
    """Test fake only; never wire this implementation into production."""

    def __init__(self) -> None:
        self._agents: dict[AgentId, Agent] = {}

    def add(self, agent: Agent) -> None:
        if agent.id in self._agents:
            raise ValueError("Agent already exists.")
        self._agents[agent.id] = agent

    def get(self, agent_id: AgentId) -> Agent | None:
        return self._agents.get(agent_id)
