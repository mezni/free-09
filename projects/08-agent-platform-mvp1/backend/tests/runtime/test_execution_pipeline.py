from uuid import uuid4

from agent_platform.application.runtime.execution_context import (
    ExecutionContext,
)
from agent_platform.application.runtime.execution_engine import EngineResult
from agent_platform.application.runtime.execution_queue import (
    ExecutionMessage,
)
from agent_platform.application.runtime.execution_runtime import (
    ExecutionRuntimeService,
)
from agent_platform.application.runtime.execution_worker import (
    ExecutionWorker,
)
from agent_platform.domain.entities.execution import Execution
from agent_platform.domain.enums import ExecutionStatus
from agent_platform.infrastructure.messaging.memory.execution_queue import (
    InMemoryExecutionQueue,
)
from agent_platform.infrastructure.persistence.memory.execution_repository import (
    InMemoryExecutionRepository,
)


class DemoEngine:
    def execute(self, context: ExecutionContext) -> EngineResult:
        return EngineResult(
            output=f"Processed agent {context.agent_id}",
        )


def test_execution_pipeline_completes_execution() -> None:
    tenant_id = uuid4()

    execution = Execution(
        tenant_id=tenant_id,
        team_id=uuid4(),
        agent_id=uuid4(),
        agent_version_id=uuid4(),
        requested_by=uuid4(),
        task="Test execution task",
    )

    repository = InMemoryExecutionRepository()
    repository.add(execution)

    queue = InMemoryExecutionQueue()

    queue.publish(
        ExecutionMessage.create(
            execution_id=execution.id,
            tenant_id=tenant_id,
        )
    )

    runtime = ExecutionRuntimeService(
        execution_repository=repository,
        engine=DemoEngine(),
    )

    worker = ExecutionWorker(
        queue=queue,
        runtime=runtime,
    )

    result = worker.process_one(timeout_seconds=0.1)

    persisted = repository.get_by_id(
        tenant_id=tenant_id,
        execution_id=execution.id,
    )

    assert result is not None
    assert result.processed is True
    assert result.runtime_result is not None
    assert result.runtime_result.status == ExecutionStatus.SUCCEEDED

    assert persisted is not None
    assert persisted.status == ExecutionStatus.SUCCEEDED
    assert persisted.started_at is not None
    assert persisted.completed_at is not None

    assert queue.pending_count == 0
    assert queue.in_flight_count == 0
