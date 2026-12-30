from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class ExecutionContext:
    execution_id: UUID
    tenant_id: UUID
    team_id: UUID
    agent_id: UUID
    agent_version_id: UUID
    requested_by: UUID
    task: str
