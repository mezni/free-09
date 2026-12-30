from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class GetExecutionQuery:
    execution_id: UUID


@dataclass(frozen=True, slots=True)
class ListExecutionsQuery:
    team_id: UUID | None = None
