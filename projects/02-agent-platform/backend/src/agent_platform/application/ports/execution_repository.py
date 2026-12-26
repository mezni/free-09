from typing import Protocol
from uuid import UUID

from agent_platform.application.models.execution_record import ExecutionRecord


class ExecutionRepository(Protocol):
    def save(self, record: ExecutionRecord) -> ExecutionRecord: ...

    def get_by_id(self, execution_id: UUID) -> ExecutionRecord | None: ...
