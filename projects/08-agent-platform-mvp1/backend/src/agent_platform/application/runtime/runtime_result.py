from dataclasses import dataclass
from uuid import UUID

from agent_platform.domain.enums import ExecutionStatus


@dataclass(frozen=True, slots=True)
class RuntimeResult:
    execution_id: UUID
    status: ExecutionStatus
    output: str | None = None
    failure_reason: str | None = None
