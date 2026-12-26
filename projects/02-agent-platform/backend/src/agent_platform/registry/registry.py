from pathlib import Path

from agent_platform.domain import AgentDefinition, AgentStatus
from agent_platform.registry.exceptions import (
    AgentNotFoundError,
    DuplicateAgentError,
)
from agent_platform.registry.loader import AgentDefinitionLoader


class AgentRegistry:
    def __init__(self, loader: AgentDefinitionLoader | None = None) -> None:
        self._loader = loader or AgentDefinitionLoader()
        self._agents: dict[str, AgentDefinition] = {}

    def register(self, agent: AgentDefinition) -> None:
        identifier = agent.identifier

        if identifier in self._agents:
            raise DuplicateAgentError(f"Agent '{identifier}' is already registered.")

        self._agents[identifier] = agent

    def load_from_directory(self, directory: Path) -> int:
        if not directory.is_dir():
            raise FileNotFoundError(f"Agent directory does not exist: {directory}")

        manifest_paths = sorted(directory.rglob("agent.yaml"))
        loaded = 0

        for manifest_path in manifest_paths:
            agent = self._loader.load(manifest_path)
            self.register(agent)
            loaded += 1

        return loaded

    def get(
        self,
        name: str,
        version: str | None = None,
    ) -> AgentDefinition:
        if version is not None:
            identifier = f"{name}:{version}"

            try:
                return self._agents[identifier]
            except KeyError as exc:
                raise AgentNotFoundError(f"Agent '{identifier}' was not found.") from exc

        matches = [agent for agent in self._agents.values() if agent.name == name]

        if not matches:
            raise AgentNotFoundError(f"Agent '{name}' was not found.")

        return max(matches, key=lambda agent: self._version_key(agent.version))

    def list(
        self,
        *,
        status: AgentStatus | None = None,
        capability: str | None = None,
    ) -> tuple[AgentDefinition, ...]:
        agents = list(self._agents.values())

        if status is not None:
            agents = [agent for agent in agents if agent.status == status]

        if capability is not None:
            agents = [agent for agent in agents if agent.has_capability(capability)]

        return tuple(sorted(agents, key=lambda agent: agent.identifier))

    @staticmethod
    def _version_key(version: str) -> tuple[int, ...]:
        try:
            parts = tuple(int(part) for part in version.split("."))

            if not parts or any(part < 0 for part in parts):
                raise ValueError

            return parts
        except ValueError as exc:
            raise ValueError(f"Unsupported version format: {version!r}") from exc
