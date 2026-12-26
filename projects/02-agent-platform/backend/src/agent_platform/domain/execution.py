from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4

from agent_platform.domain.enums import (
    ExecutionStatus,
    TraceEventType,
)
from agent_platform.domain.exceptions import (
    InvalidExecutionTransitionError,
)
from agent_platform.domain.result import AgentResult


@dataclass(frozen=True, slots=True)
class TraceEvent:
    event_type: TraceEventType
    timestamp: datetime
    message: str
    metadata: dict[str, str | int | float | bool | None] = field(default_factory=dict)

    @classmethod
    def create(
        cls,
        event_type: TraceEventType,
        message: str,
        metadata: dict[str, str | int | float | bool | None] | None = None,
    ) -> "TraceEvent":
        return cls(
            event_type=event_type,
            timestamp=datetime.now(UTC),
            message=message,
            metadata=metadata or {},
        )


@dataclass(frozen=True, slots=True)
class AgentExecution:
    id: UUID
    agent_name: str
    agent_version: str
    requested_by: str
    status: ExecutionStatus
    created_at: datetime
    started_at: datetime | None = None
    completed_at: datetime | None = None
    result: AgentResult | None = None
    error_message: str | None = None
    trace: tuple[TraceEvent, ...] = field(default_factory=tuple)

    @classmethod
    def create(
        cls,
        agent_name: str,
        agent_version: str,
        requested_by: str,
    ) -> "AgentExecution":
        return cls(
            id=uuid4(),
            agent_name=agent_name,
            agent_version=agent_version,
            requested_by=requested_by,
            status=ExecutionStatus.PENDING,
            created_at=datetime.now(UTC),
            trace=(
                TraceEvent.create(
                    TraceEventType.EXECUTION_CREATED,
                    "Execution created.",
                ),
            ),
        )

    def start(self) -> "AgentExecution":
        if self.status != ExecutionStatus.PENDING:
            raise InvalidExecutionTransitionError(
                f"Cannot start execution in state '{self.status}'."
            )

        now = datetime.now(UTC)

        return self._with_event(
            status=ExecutionStatus.RUNNING,
            started_at=now,
            event_type=TraceEventType.AGENT_STARTED,
            message="Agent execution started.",
        )

    def succeed(self, result: AgentResult) -> "AgentExecution":
        if self.status != ExecutionStatus.RUNNING:
            raise InvalidExecutionTransitionError("Only running executions can succeed.")

        if result.status != "succeeded":
            raise InvalidExecutionTransitionError(
                "A successful execution requires a successful result."
            )

        return self._with_event(
            status=ExecutionStatus.SUCCEEDED,
            completed_at=datetime.now(UTC),
            result=result,
            event_type=TraceEventType.EXECUTION_COMPLETED,
            message="Execution completed successfully.",
        )

    def fail(self, error_message: str) -> "AgentExecution":
        if self.status != ExecutionStatus.RUNNING:
            raise InvalidExecutionTransitionError("Only running executions can fail.")

        if not error_message.strip():
            raise InvalidExecutionTransitionError("Failure message cannot be empty.")

        return self._with_event(
            status=ExecutionStatus.FAILED,
            completed_at=datetime.now(UTC),
            error_message=error_message,
            event_type=TraceEventType.AGENT_FAILED,
            message="Agent execution failed.",
        )

    def _with_event(
        self,
        *,
        status: ExecutionStatus,
        event_type: TraceEventType,
        message: str,
        started_at: datetime | None = None,
        completed_at: datetime | None = None,
        result: AgentResult | None = None,
        error_message: str | None = None,
    ) -> "AgentExecution":
        event = TraceEvent.create(event_type, message)

        return AgentExecution(
            id=self.id,
            agent_name=self.agent_name,
            agent_version=self.agent_version,
            requested_by=self.requested_by,
            status=status,
            created_at=self.created_at,
            started_at=started_at or self.started_at,
            completed_at=completed_at or self.completed_at,
            result=result if result is not None else self.result,
            error_message=(error_message if error_message is not None else self.error_message),
            trace=(*self.trace, event),
        )
