from threading import RLock
from uuid import UUID

from agent_platform.domain.entities import Execution
from agent_platform.domain.repositories import ExecutionRepository


class InMemoryExecutionRepository(ExecutionRepository):
    def __init__(self) -> None:
        self._executions: dict[UUID, Execution] = {}
        self._lock = RLock()

    def add(self, execution: Execution) -> None:
        with self._lock:
            if execution.id in self._executions:
                raise ValueError(f"Execution '{execution.id}' already exists.")

            self._executions[execution.id] = execution

    def get_by_id(self, tenant_id: UUID, execution_id: UUID) -> Execution | None:
        with self._lock:
            execution = self._executions.get(execution_id)

            if execution is None or execution.tenant_id != tenant_id:
                return None

            return execution

    def update(self, execution: Execution) -> None:
        with self._lock:
            existing = self._executions.get(execution.id)

            if existing is None:
                raise ValueError("Execution does not exist")

            if existing.tenant_id != execution.tenant_id:
                raise ValueError("Execution tenant cannot be changed")

            self._executions[execution.id] = execution

    def list_by_scope(
        self,
        tenant_id: UUID,
        team_ids: frozenset[UUID],
    ) -> list[Execution]:
        with self._lock:
            return [
                execution
                for execution in self._executions.values()
                if execution.tenant_id == tenant_id and execution.team_id in team_ids
            ]
