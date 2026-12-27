from agent_platform.modules.agent_registry.infrastructure.json_repository import (
    JsonAgentRepository,
)


class ListAgents:
    def __init__(self, repository: JsonAgentRepository) -> None:
        self._repository = repository

    def execute(self) -> list[dict]:
        return [
            {
                "name": agent.name,
                "version": agent.version,
                "capabilities": list(agent.capabilities),
            }
            for agent in self._repository.list_enabled()
        ]
