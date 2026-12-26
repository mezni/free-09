from dataclasses import FrozenInstanceError

import pytest
from agent_platform.domain import (
    AgentCapability,
    AgentDefinition,
    AgentExecution,
    AgentPermission,
    AgentResult,
    AgentStatus,
    ExecutionStatus,
    Finding,
    FindingSeverity,
)
from agent_platform.domain.exceptions import (
    InvalidAgentDefinitionError,
    InvalidExecutionTransitionError,
)


def create_agent() -> AgentDefinition:
    return AgentDefinition(
        name="code-review-agent",
        version="1.0.0",
        description="Reviews source code against enterprise standards.",
        owner="developer-productivity",
        runtime="python",
        capabilities=(
            AgentCapability(
                name="code-review",
                description="Analyze source code.",
            ),
        ),
        requested_permissions=(
            AgentPermission(
                resource="source",
                actions=frozenset({"read"}),
            ),
        ),
        status=AgentStatus.PUBLISHED,
    )


def create_result() -> AgentResult:
    return AgentResult(
        status="succeeded",
        summary="Code review completed.",
        findings=(
            Finding(
                rule_id="SEC-001",
                message="Potential hardcoded secret.",
                severity=FindingSeverity.HIGH,
                file_path="sample.py",
                line_number=3,
                recommendation="Use a secret manager.",
            ),
            Finding(
                rule_id="QUAL-001",
                message="TODO comment found.",
                severity=FindingSeverity.LOW,
                file_path="sample.py",
                line_number=8,
            ),
        ),
    )


def test_agent_definition() -> None:
    agent = create_agent()

    assert agent.identifier == "code-review-agent:1.0.0"
    assert agent.is_invocable
    assert agent.has_capability("code-review")
    assert agent.requests_permission("source", "read")
    assert not agent.requests_permission("source", "write")


def test_agent_requires_capability() -> None:
    with pytest.raises(InvalidAgentDefinitionError):
        AgentDefinition(
            name="invalid-agent",
            version="1.0.0",
            description="Invalid agent",
            owner="team",
            runtime="python",
            capabilities=(),
            requested_permissions=(),
        )


def test_agent_definition_is_immutable() -> None:
    agent = create_agent()

    with pytest.raises(FrozenInstanceError):
        agent.name = "another-agent"  # type: ignore[misc]


def test_agent_result_counts_findings() -> None:
    result = create_result()

    assert result.finding_count == 2
    assert result.count_by_severity(FindingSeverity.HIGH) == 1
    assert result.count_by_severity(FindingSeverity.LOW) == 1
    assert result.count_by_severity(FindingSeverity.CRITICAL) == 0


def test_execution_lifecycle_success() -> None:
    execution = AgentExecution.create(
        agent_name="code-review-agent",
        agent_version="1.0.0",
        requested_by="developer-1",
    )

    assert execution.status == ExecutionStatus.PENDING
    assert len(execution.trace) == 1

    running = execution.start()

    assert running.status == ExecutionStatus.RUNNING
    assert running.started_at is not None
    assert len(running.trace) == 2

    completed = running.succeed(create_result())

    assert completed.status == ExecutionStatus.SUCCEEDED
    assert completed.completed_at is not None
    assert completed.result is not None
    assert completed.result.finding_count == 2
    assert len(completed.trace) == 3

    # The original objects remain unchanged.
    assert execution.status == ExecutionStatus.PENDING
    assert running.status == ExecutionStatus.RUNNING


def test_execution_lifecycle_failure() -> None:
    execution = AgentExecution.create(
        agent_name="code-review-agent",
        agent_version="1.0.0",
        requested_by="developer-1",
    )

    failed = execution.start().fail("Agent process timed out.")

    assert failed.status == ExecutionStatus.FAILED
    assert failed.error_message == "Agent process timed out."
    assert failed.completed_at is not None


def test_cannot_start_execution_twice() -> None:
    execution = AgentExecution.create(
        agent_name="code-review-agent",
        agent_version="1.0.0",
        requested_by="developer-1",
    )

    with pytest.raises(InvalidExecutionTransitionError):
        execution.start().start()


def test_cannot_complete_pending_execution() -> None:
    execution = AgentExecution.create(
        agent_name="code-review-agent",
        agent_version="1.0.0",
        requested_by="developer-1",
    )

    with pytest.raises(InvalidExecutionTransitionError):
        execution.succeed(create_result())


def test_cannot_fail_pending_execution() -> None:
    execution = AgentExecution.create(
        agent_name="code-review-agent",
        agent_version="1.0.0",
        requested_by="developer-1",
    )

    with pytest.raises(InvalidExecutionTransitionError):
        execution.fail("Unexpected failure.")


def test_published_state_is_required_for_invocation() -> None:
    agent = create_agent()

    draft_agent = AgentDefinition(
        name=agent.name,
        version=agent.version,
        description=agent.description,
        owner=agent.owner,
        runtime=agent.runtime,
        capabilities=agent.capabilities,
        requested_permissions=agent.requested_permissions,
        status=AgentStatus.DRAFT,
    )

    assert not draft_agent.is_invocable
