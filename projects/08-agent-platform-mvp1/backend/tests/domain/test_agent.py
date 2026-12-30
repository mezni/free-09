from uuid import uuid4

import pytest

from agent_platform.domain.entities import Agent
from agent_platform.domain.enums import AgentStatus
from agent_platform.domain.exceptions import InvalidAgentError


def create_agent() -> Agent:
    return Agent(
        tenant_id=uuid4(),
        team_id=uuid4(),
        name="Code Review Agent",
        slug="code-review-agent",
        description="Reviews application code.",
        owner_id=uuid4(),
    )


def test_create_agent() -> None:
    agent = create_agent()

    assert agent.status == AgentStatus.ACTIVE
    assert agent.name == "Code Review Agent"


def test_disable_and_enable_agent() -> None:
    agent = create_agent()

    agent.disable()
    assert agent.status == AgentStatus.DISABLED

    agent.enable()
    assert agent.status == AgentStatus.ACTIVE


def test_archived_agent_cannot_be_enabled() -> None:
    agent = create_agent()
    agent.archive()

    with pytest.raises(InvalidAgentError):
        agent.enable()


def test_agent_requires_valid_slug() -> None:
    with pytest.raises(InvalidAgentError):
        Agent(
            tenant_id=uuid4(),
            team_id=uuid4(),
            name="Agent",
            slug="Invalid Slug",
            description="Description",
            owner_id=uuid4(),
        )
