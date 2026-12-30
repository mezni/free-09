from typing import Protocol
from uuid import UUID

from agent_platform.domain.entities import Agent, AgentVersion


class AgentRepository(Protocol):
    def add(self, agent: Agent) -> None: ...

    def get_by_id(self, tenant_id: UUID, agent_id: UUID) -> Agent | None: ...

    def get_by_slug(self, tenant_id: UUID, slug: str) -> Agent | None: ...

    def list_by_scope(
        self,
        tenant_id: UUID,
        team_id: UUID | None = None,
    ) -> list[Agent]: ...

    def add_version(self, version: AgentVersion) -> None: ...

    def get_versions(self, agent_id: UUID) -> list[AgentVersion]: ...

    def get_version(
        self,
        agent_id: UUID,
        version_id: UUID,
    ) -> AgentVersion | None: ...
