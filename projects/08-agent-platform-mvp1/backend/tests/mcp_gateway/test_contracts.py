from uuid import uuid4

import pytest
from pydantic import ValidationError

from agent_platform.application.mcp_gateway.contracts import (
    GetAgentRequest,
    GetExecutionRequest,
    InvokeAgentRequest,
    ListAgentsRequest,
)


def test_list_agents_request_accepts_optional_team() -> None:
    request = ListAgentsRequest()

    assert request.team_id is None


def test_list_agents_request_accepts_team_id() -> None:
    team_id = uuid4()

    request = ListAgentsRequest(team_id=team_id)

    assert request.team_id == team_id


def test_get_agent_request_requires_agent_id() -> None:
    agent_id = uuid4()

    request = GetAgentRequest(agent_id=agent_id)

    assert request.agent_id == agent_id


def test_get_execution_request_requires_execution_id() -> None:
    execution_id = uuid4()

    request = GetExecutionRequest(execution_id=execution_id)

    assert request.execution_id == execution_id


def test_invoke_agent_request_accepts_valid_task() -> None:
    request = InvokeAgentRequest(
        agent_id=uuid4(),
        agent_version_id=uuid4(),
        task="Review the insurance contracts API.",
    )

    assert request.task == "Review the insurance contracts API."


@pytest.mark.parametrize("task", ["", "   "])
def test_invoke_agent_request_rejects_empty_task(task: str) -> None:
    with pytest.raises(ValidationError):
        InvokeAgentRequest(
            agent_id=uuid4(),
            agent_version_id=uuid4(),
            task=task,
        )


def test_invoke_agent_request_rejects_oversized_task() -> None:
    with pytest.raises(ValidationError):
        InvokeAgentRequest(
            agent_id=uuid4(),
            agent_version_id=uuid4(),
            task="x" * 10_001,
        )


def test_requests_reject_unexpected_fields() -> None:
    with pytest.raises(ValidationError):
        ListAgentsRequest(
            tenant_id=uuid4(),
        )


def test_requests_are_immutable() -> None:
    request = GetAgentRequest(agent_id=uuid4())

    with pytest.raises(ValidationError):
        request.agent_id = uuid4()
