from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class GetAgentQuery:
    agent_id: UUID


@dataclass(frozen=True, slots=True)
class ListAgentsQuery:
    team_id: UUID | None = None


@dataclass(frozen=True, slots=True)
class ListAgentVersionsQuery:
    agent_id: UUID
