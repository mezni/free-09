from threading import RLock
from uuid import UUID

from agent_platform.domain.entities import Agent, AgentVersion
from agent_platform.domain.repositories import AgentRepository


class InMemoryAgentRepository(AgentRepository):
    def __init__(self) -> None:
        self._agents: dict[UUID, Agent] = {}
        self._versions: dict[UUID, list[AgentVersion]] = {}
        self._lock = RLock()

    def add(self, agent: Agent) -> None:
        with self._lock:
            if agent.id in self._agents:
                raise ValueError(f"Agent '{agent.id}' already exists.")

            if self.get_by_slug(agent.tenant_id, agent.slug) is not None:
                raise ValueError(
                    f"Agent slug '{agent.slug}' already exists in this tenant."
                )

            self._agents[agent.id] = agent
            self._versions[agent.id] = []

    def get_by_id(self, tenant_id: UUID, agent_id: UUID) -> Agent | None:
        with self._lock:
            agent = self._agents.get(agent_id)

            if agent is None or agent.tenant_id != tenant_id:
                return None

            return agent

    def get_by_slug(self, tenant_id: UUID, slug: str) -> Agent | None:
        with self._lock:
            return next(
                (
                    agent
                    for agent in self._agents.values()
                    if agent.tenant_id == tenant_id and agent.slug == slug
                ),
                None,
            )

    def list_by_scope(
        self,
        tenant_id: UUID,
        team_id: UUID | None = None,
    ) -> list[Agent]:
        with self._lock:
            return [
                agent
                for agent in self._agents.values()
                if agent.tenant_id == tenant_id
                and (team_id is None or agent.team_id == team_id)
            ]

    def add_version(self, version: AgentVersion) -> None:
        with self._lock:
            if version.agent_id not in self._agents:
                raise ValueError("Cannot add a version to an unknown agent.")

            versions = self._versions[version.agent_id]

            if any(existing.version == version.version for existing in versions):
                raise ValueError(
                    f"Version '{version.version}' already exists for this agent."
                )

            versions.append(version)

    def get_versions(self, agent_id: UUID) -> list[AgentVersion]:
        with self._lock:
            return list(self._versions.get(agent_id, []))

    def get_version(
        self,
        agent_id: UUID,
        version_id: UUID,
    ) -> AgentVersion | None:
        with self._lock:
            return next(
                (
                    version
                    for version in self._versions.get(agent_id, [])
                    if version.id == version_id
                ),
                None,
            )
