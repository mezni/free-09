from dataclasses import dataclass
from uuid import UUID

from agent_platform.application.runtime.runtime_result import RuntimeResult


@dataclass(frozen=True, slots=True)
class WorkerResult:
    execution_id: UUID
    processed: bool
    runtime_result: RuntimeResult | None = None
    error: str | None = None
