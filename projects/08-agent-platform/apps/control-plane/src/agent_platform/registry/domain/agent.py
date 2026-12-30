from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import uuid4

from agent_platform.registry.domain.enums import AgentStatus
from agent_platform.registry.domain.exceptions import InvalidAgentTransitionError
from agent_platform.registry.domain.identity import AgentId, TenantId
from agent_platform.registry.domain.value_objects import AgentDescription, AgentName


@dataclass(slots=True)
class Agent:
    id: AgentId
    tenant_id: TenantId
    owner_id: str
    name: AgentName
    description: AgentDescription
    status: AgentStatus
    created_at: datetime
    updated_at: datetime

    @classmethod
    def create(
        cls,
        *,
        tenant_id: TenantId,
        owner_id: str,
        name: str,
        description: str = "",
    ) -> "Agent":
        normalized_owner_id = owner_id.strip()
        if not normalized_owner_id:
            raise ValueError("owner_id must not be empty.")

        now = datetime.now(UTC)
        return cls(
            id=AgentId(uuid4()),
            tenant_id=tenant_id,
            owner_id=normalized_owner_id,
            name=AgentName(name),
            description=AgentDescription(description),
            status=AgentStatus.DRAFT,
            created_at=now,
            updated_at=now,
        )

    def publish(self) -> None:
        if self.status is not AgentStatus.DRAFT:
            raise InvalidAgentTransitionError(
                f"Cannot publish an agent in '{self.status.value}' state."
            )
        self.status = AgentStatus.PUBLISHED
        self._touch()

    def archive(self) -> None:
        if self.status is AgentStatus.ARCHIVED:
            raise InvalidAgentTransitionError("Agent is already archived.")
        self.status = AgentStatus.ARCHIVED
        self._touch()

    def _touch(self) -> None:
        self.updated_at = datetime.now(UTC)
