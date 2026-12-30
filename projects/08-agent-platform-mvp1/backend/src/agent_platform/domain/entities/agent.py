import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4

from agent_platform.domain.enums import AgentStatus
from agent_platform.domain.exceptions import InvalidAgentError


def utc_now() -> datetime:
    return datetime.now(UTC)


@dataclass(slots=True)
class Agent:
    tenant_id: UUID
    team_id: UUID
    name: str
    slug: str
    description: str
    owner_id: UUID

    id: UUID = field(default_factory=uuid4)
    status: AgentStatus = AgentStatus.ACTIVE
    created_at: datetime = field(default_factory=utc_now)
    updated_at: datetime = field(default_factory=utc_now)

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise InvalidAgentError("Agent name cannot be empty.")

        if len(self.name) > 100:
            raise InvalidAgentError("Agent name cannot exceed 100 characters.")

        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", self.slug):
            raise InvalidAgentError(
                "Agent slug must use lowercase letters, numbers, and hyphens."
            )

        if len(self.description) > 1000:
            raise InvalidAgentError("Agent description cannot exceed 1000 characters.")

        if self.created_at.tzinfo is None or self.updated_at.tzinfo is None:
            raise InvalidAgentError("Agent timestamps must be timezone-aware.")

    def disable(self) -> None:
        if self.status == AgentStatus.ARCHIVED:
            raise InvalidAgentError("An archived agent cannot be disabled.")

        self.status = AgentStatus.DISABLED
        self.updated_at = utc_now()

    def enable(self) -> None:
        if self.status == AgentStatus.ARCHIVED:
            raise InvalidAgentError("An archived agent cannot be enabled.")

        self.status = AgentStatus.ACTIVE
        self.updated_at = utc_now()

    def archive(self) -> None:
        self.status = AgentStatus.ARCHIVED
        self.updated_at = utc_now()
