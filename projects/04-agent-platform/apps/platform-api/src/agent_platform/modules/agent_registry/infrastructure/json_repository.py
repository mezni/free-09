import json
from pathlib import Path

from agent_platform.modules.agent_registry.domain.models import AgentDefinition


class JsonAgentRepository:
    def __init__(self, catalog_path: Path) -> None:
        self._catalog_path = catalog_path

    def list_enabled(self) -> list[AgentDefinition]:
        if not self._catalog_path.is_file():
            raise FileNotFoundError(f"Agent catalog not found: {self._catalog_path}")

        payload = json.loads(self._catalog_path.read_text(encoding="utf-8"))
        agents = payload.get("agents", [])
        return [self._to_agent(item) for item in agents if item.get("enabled", False)]

    def get(self, name: str) -> AgentDefinition:
        for agent in self.list_enabled():
            if agent.name == name:
                return agent
        raise ValueError(f"Unknown or disabled agent: {name}")

    @staticmethod
    def _to_agent(item: dict) -> AgentDefinition:
        return AgentDefinition(
            name=item["name"],
            version=item["version"],
            enabled=bool(item.get("enabled", False)),
            entrypoint=item["entrypoint"],
            capabilities=tuple(item.get("capabilities", [])),
            permissions=tuple(item.get("permissions", [])),
            timeout_seconds=int(item.get("timeoutSeconds", 15)),
        )
