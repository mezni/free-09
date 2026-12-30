from uuid import uuid4

import pytest

from agent_platform.application.runtime.execution_context import (
    ExecutionContext,
)
from agent_platform.application.runtime.execution_engine import EngineResult
from agent_platform.application.runtime.execution_runtime import (
    ExecutionRuntimeService,
)
from agent_platform.domain.entities.execution import Execution
from agent_platform.domain.enums import ExecutionStatus
from agent_platform.infrastructure.persistence.memory.execution_repository import (
    InMemoryExecutionRepository,
)


class SuccessfulEngine:
    def execute(self, context: ExecutionContext) -> EngineResult:
        return EngineResult(output="Agent completed successfully")


class FailingEngine:
    def execute(self, context: ExecutionContext) -> EngineResult:
        raise RuntimeError("Simulated engine failure")


@pytest.fixture
def execution_data():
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

    return repository, execution


def test_runtime_completes_execution(execution_data) -> None:
    repository, execution = execution_data

    runtime = ExecutionRuntimeService(
        execution_repository=repository,
        engine=SuccessfulEngine(),
    )

    result = runtime.run(
        execution_id=execution.id,
        tenant_id=execution.tenant_id,
    )

    persisted = repository.get_by_id(
        tenant_id=execution.tenant_id,
        execution_id=execution.id,
    )

    assert result.status == ExecutionStatus.SUCCEEDED
    assert result.output == "Agent completed successfully"
    assert persisted is not None
    assert persisted.status == ExecutionStatus.SUCCEEDED
    assert persisted.started_at is not None
    assert persisted.completed_at is not None


def test_runtime_records_engine_failure(execution_data) -> None:
    repository, execution = execution_data

    runtime = ExecutionRuntimeService(
        execution_repository=repository,
        engine=FailingEngine(),
    )

    result = runtime.run(
        execution_id=execution.id,
        tenant_id=execution.tenant_id,
    )

    persisted = repository.get_by_id(
        tenant_id=execution.tenant_id,
        execution_id=execution.id,
    )

    assert result.status == ExecutionStatus.FAILED
    assert result.failure_reason == "Simulated engine failure"
    assert persisted is not None
    assert persisted.status == ExecutionStatus.FAILED
    assert persisted.completed_at is not None


def test_runtime_rejects_unknown_execution() -> None:
    repository = InMemoryExecutionRepository()

    runtime = ExecutionRuntimeService(
        execution_repository=repository,
        engine=SuccessfulEngine(),
    )

    with pytest.raises(ValueError, match="Execution not found"):
        runtime.run(
            execution_id=uuid4(),
            tenant_id=uuid4(),
        )


def test_runtime_rejects_execution_from_another_tenant(
    execution_data,
) -> None:
    repository, execution = execution_data

    runtime = ExecutionRuntimeService(
        execution_repository=repository,
        engine=SuccessfulEngine(),
    )

    with pytest.raises(ValueError, match="Execution not found"):
        runtime.run(
            execution_id=execution.id,
            tenant_id=uuid4(),
        )


def test_runtime_rejects_non_queued_execution(execution_data) -> None:
    repository, execution = execution_data

    execution.start()
    repository.update(execution)

    runtime = ExecutionRuntimeService(
        execution_repository=repository,
        engine=SuccessfulEngine(),
    )

    with pytest.raises(ValueError, match="cannot start"):
        runtime.run(
            execution_id=execution.id,
            tenant_id=execution.tenant_id,
        )
