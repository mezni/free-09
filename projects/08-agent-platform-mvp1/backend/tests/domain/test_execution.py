from uuid import uuid4

import pytest

from agent_platform.domain.entities import Execution
from agent_platform.domain.enums import ExecutionStatus
from agent_platform.domain.exceptions import InvalidExecutionTransitionError


def create_execution() -> Execution:
    return Execution(
        task="Review the insurance contracts API.",
        tenant_id=uuid4(),
        team_id=uuid4(),
        agent_id=uuid4(),
        agent_version_id=uuid4(),
        requested_by=uuid4(),
    )


def test_execution_lifecycle_success() -> None:
    execution = create_execution()

    assert execution.status == ExecutionStatus.QUEUED

    execution.start()
    assert execution.status == ExecutionStatus.RUNNING
    assert execution.started_at is not None

    execution.succeed("Execution completed successfully")
    assert execution.status == ExecutionStatus.SUCCEEDED
    assert execution.completed_at is not None
    assert execution.output == "Execution completed successfully"
    assert execution.failure_reason is None


def test_execution_failure() -> None:
    execution = create_execution()
    execution.start()
    execution.fail("Runtime failure")

    assert execution.status == ExecutionStatus.FAILED
    assert execution.failure_reason == "Runtime failure"


def test_execution_cancellation() -> None:
    execution = create_execution()
    execution.cancel()

    assert execution.status == ExecutionStatus.CANCELLED


def test_cannot_start_execution_twice() -> None:
    execution = create_execution()
    execution.start()

    with pytest.raises(InvalidExecutionTransitionError):
        execution.start()


def test_terminal_execution_cannot_be_cancelled() -> None:
    execution = create_execution()
    execution.start()
    execution.succeed()

    with pytest.raises(InvalidExecutionTransitionError):
        execution.cancel()


def test_failure_requires_reason() -> None:
    execution = create_execution()

    with pytest.raises(InvalidExecutionTransitionError):
        execution.fail(" ")

def test_execution_success_rejects_empty_output() -> None:
    execution = create_execution()
    execution.start()

    with pytest.raises(InvalidExecutionTransitionError):
        execution.succeed(" ")


def test_execution_success_rejects_output_over_limit() -> None:
    execution = create_execution()
    execution.start()

    with pytest.raises(InvalidExecutionTransitionError):
        execution.succeed("x" * 20_001)


def test_execution_failure_does_not_keep_output() -> None:
    execution = create_execution()
    execution.start()
    execution.fail("Runtime failure")

    assert execution.output is None
