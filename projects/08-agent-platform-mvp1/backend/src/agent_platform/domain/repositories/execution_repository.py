from typing import Protocol
from uuid import UUID

from agent_platform.domain.entities import Execution


class ExecutionRepository(Protocol):
    def add(self, execution: Execution) -> None: ...

    def get_by_id(
        self,
        tenant_id: UUID,
        execution_id: UUID,
    ) -> Execution | None: ...

    def list_by_scope(
        self,
        tenant_id: UUID,
        team_ids: frozenset[UUID],
    ) -> list[Execution]: ...

    def update(self, execution: Execution) -> None:
        """Persist changes to an existing execution."""
        ...
