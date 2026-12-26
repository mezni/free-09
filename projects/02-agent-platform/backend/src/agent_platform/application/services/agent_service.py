from agent_platform.domain.agent import AgentDefinition
from agent_platform.registry.registry import AgentRegistry


class AgentService:
    def __init__(self, registry: AgentRegistry) -> None:
        self.registry = registry

    def list_agents(self) -> list[AgentDefinition]:
        return self.registry.list()

    def get_agent(self, name: str) -> AgentDefinition:
        return self.registry.get(name)
