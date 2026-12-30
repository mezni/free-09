from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from types import MappingProxyType
from uuid import UUID, uuid4

from agent_platform.domain.entities.agent import utc_now
from agent_platform.domain.enums import TraceEventType


@dataclass(frozen=True, slots=True)
class TraceEvent:
    tenant_id: UUID
    team_id: UUID
    execution_id: UUID
    sequence: int
    event_type: TraceEventType

    id: UUID = field(default_factory=uuid4)
    occurred_at: datetime = field(default_factory=utc_now)
    actor_id: UUID | None = None
    details: Mapping[str, object] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.sequence < 1:
            raise ValueError("Trace event sequence must be positive.")

        if self.occurred_at.tzinfo is None:
            raise ValueError("Trace event timestamp must be timezone-aware.")

        object.__setattr__(
            self,
            "details",
            MappingProxyType(dict(self.details)),
        )
