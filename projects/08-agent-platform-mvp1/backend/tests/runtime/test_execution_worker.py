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
from agent_platform.domain.entities.execution import Execution
from agent_platform.domain.enums import ExecutionStatus
from agent_platform.infrastructure.messaging.memory.execution_queue import (
    InMemoryExecutionQueue,
)
from agent_platform.infrastructure.persistence.memory.execution_repository import (
    InMemoryExecutionRepository,
)


class SuccessfulEngine:
    def execute(self, context: ExecutionContext) -> EngineResult:
        return EngineResult(output="Completed")


class FailingEngine:
    def execute(self, context: ExecutionContext) -> EngineResult:
        raise RuntimeError("Engine failed")


class UnexpectedRuntimeFailure:
    def run(self, execution_id, tenant_id):
        raise RuntimeError("Unexpected runtime failure")


def create_execution():
    tenant_id = uuid4()

    execution = Execution(
        tenant_id=tenant_id,
        team_id=uuid4(),
        agent_id=uuid4(),
        agent_version_id=uuid4(),
        requested_by=uuid4(),
        task="Test execution task",
    )

    return execution


def create_worker(engine=None):
    queue = InMemoryExecutionQueue()
    repository = InMemoryExecutionRepository()

    execution = create_execution()
    repository.add(execution)

    queue.publish(
        ExecutionMessage.create(
            execution_id=execution.id,
            tenant_id=execution.tenant_id,
        )
    )

    runtime = ExecutionRuntimeService(
        execution_repository=repository,
        engine=engine or SuccessfulEngine(),
    )

    from agent_platform.application.runtime.execution_worker import (
        ExecutionWorker,
    )

    worker = ExecutionWorker(
        queue=queue,
        runtime=runtime,
    )

    return worker, queue, repository, execution


def test_worker_processes_execution() -> None:
    worker, queue, repository, execution = create_worker()

    result = worker.process_one(timeout_seconds=0.1)

    persisted = repository.get_by_id(
        tenant_id=execution.tenant_id,
        execution_id=execution.id,
    )

    assert result is not None
    assert result.processed is True
    assert result.runtime_result is not None
    assert result.runtime_result.status == ExecutionStatus.SUCCEEDED

    assert persisted is not None
    assert persisted.status == ExecutionStatus.SUCCEEDED
    assert queue.pending_count == 0
    assert queue.in_flight_count == 0


def test_worker_acknowledges_recorded_execution_failure() -> None:
    worker, queue, repository, execution = create_worker(
        engine=FailingEngine(),
    )

    result = worker.process_one(timeout_seconds=0.1)

    persisted = repository.get_by_id(
        tenant_id=execution.tenant_id,
        execution_id=execution.id,
    )

    assert result is not None
    assert result.processed is True
    assert result.runtime_result is not None
    assert result.runtime_result.status == ExecutionStatus.FAILED

    assert persisted is not None
    assert persisted.status == ExecutionStatus.FAILED
    assert queue.pending_count == 0
    assert queue.in_flight_count == 0


def test_worker_requeues_unexpected_runtime_failure() -> None:
    queue = InMemoryExecutionQueue()
    execution = create_execution()

    queue.publish(
        ExecutionMessage.create(
            execution_id=execution.id,
            tenant_id=execution.tenant_id,
        )
    )

    from agent_platform.application.runtime.execution_worker import (
        ExecutionWorker,
    )

    worker = ExecutionWorker(
        queue=queue,
        runtime=UnexpectedRuntimeFailure(),
    )

    result = worker.process_one(timeout_seconds=0.1)

    assert result is not None
    assert result.processed is False
    assert result.error == "Unexpected runtime failure"
    assert queue.pending_count == 1
    assert queue.in_flight_count == 0


def test_worker_returns_none_when_queue_is_empty() -> None:
    queue = InMemoryExecutionQueue()

    from agent_platform.application.runtime.execution_worker import (
        ExecutionWorker,
    )

    worker = ExecutionWorker(
        queue=queue,
        runtime=UnexpectedRuntimeFailure(),
    )

    assert worker.process_one(timeout_seconds=0.01) is None
