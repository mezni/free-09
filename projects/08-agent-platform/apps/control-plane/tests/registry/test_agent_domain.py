from datetime import UTC
from uuid import uuid4

import pytest

from agent_platform.registry.domain.agent import Agent
from agent_platform.registry.domain.enums import AgentStatus
from agent_platform.registry.domain.exceptions import (
    InvalidAgentNameError,
    InvalidAgentTransitionError,
)
from agent_platform.registry.domain.identity import TenantId
from agent_platform.registry.domain.value_objects import AgentName


def create_agent() -> Agent:
    return Agent.create(
        tenant_id=TenantId(uuid4()),
        owner_id="user-123",
        name="  Code Review  ",
        description="  Reviews proposed changes.  ",
    )


def test_create_agent_starts_as_draft_and_normalizes_text() -> None:
    agent = create_agent()
    assert agent.status is AgentStatus.DRAFT
    assert agent.name.value == "Code Review"
    assert agent.description.value == "Reviews proposed changes."
    assert agent.created_at.tzinfo == UTC
    assert agent.updated_at == agent.created_at


def test_publish_transitions_draft_to_published() -> None:
    agent = create_agent()
    agent.publish()
    assert agent.status is AgentStatus.PUBLISHED
    assert agent.updated_at >= agent.created_at


def test_cannot_publish_published_agent_again() -> None:
    agent = create_agent()
    agent.publish()
    with pytest.raises(InvalidAgentTransitionError):
        agent.publish()


def test_archive_transitions_draft_to_archived() -> None:
    agent = create_agent()
    agent.archive()
    assert agent.status is AgentStatus.ARCHIVED


def test_archived_agent_cannot_be_published() -> None:
    agent = create_agent()
    agent.archive()
    with pytest.raises(InvalidAgentTransitionError):
        agent.publish()


def test_agent_name_rejects_empty_value() -> None:
    with pytest.raises(InvalidAgentNameError):
        AgentName("   ")


def test_agent_name_rejects_more_than_100_characters() -> None:
    with pytest.raises(InvalidAgentNameError):
        AgentName("a" * 101)


def test_create_agent_rejects_empty_owner_id() -> None:
    with pytest.raises(ValueError, match="owner_id"):
        Agent.create(
            tenant_id=TenantId(uuid4()),
            owner_id=" ",
            name="Valid name",
        )
