from dataclasses import dataclass
from uuid import UUID, uuid4


@dataclass(frozen=True, slots=True)
class ExecutionMessage:
    execution_id: UUID
    tenant_id: UUID
    message_id: UUID

    @classmethod
    def create(
        cls,
        execution_id: UUID,
        tenant_id: UUID,
    ) -> "ExecutionMessage":
        return cls(
            execution_id=execution_id,
            tenant_id=tenant_id,
            message_id=uuid4(),
        )


@dataclass(frozen=True, slots=True)
class ExecutionDelivery:
    receipt_id: UUID
    message: ExecutionMessage


class ExecutionQueue:
    """Port defining the execution queue contract."""

    def publish(self, message: ExecutionMessage) -> None:
        raise NotImplementedError

    def receive(
        self,
        timeout_seconds: float = 1.0,
    ) -> ExecutionDelivery | None:
        raise NotImplementedError

    def acknowledge(self, receipt_id: UUID) -> None:
        raise NotImplementedError

    def reject(
        self,
        receipt_id: UUID,
        requeue: bool = True,
    ) -> None:
        raise NotImplementedError
