from uuid import uuid4

import pytest

from agent_platform.application.registry.commands import RegisterAgentCommand
from agent_platform.application.registry.service import AgentAlreadyExistsError
from agent_platform.authorization import AccessDeniedError, ActorContext
from agent_platform.domain.enums import AgentStatus


def test_register_agent(registry, actor, team_id, definition_path):
    agent = registry.register(
        actor,
        RegisterAgentCommand(team_id, str(definition_path)),
    )

    assert agent.slug == "code-review"
    assert agent.status == AgentStatus.ACTIVE
    assert agent.tenant_id == actor.tenant_id
    assert agent.owner_id == actor.user_id


def test_register_agent_creates_initial_version(
    registry,
    repository,
    actor,
    team_id,
    definition_path,
):
    agent = registry.register(
        actor,
        RegisterAgentCommand(team_id, str(definition_path)),
    )

    versions = repository.get_versions(agent.id)

    assert len(versions) == 1
    assert versions[0].version == "1.0.0"
    assert versions[0].created_by == actor.user_id
    assert len(versions[0].definition_hash) == 64


def test_duplicate_agent_slug_is_rejected(
    registry,
    actor,
    team_id,
    definition_path,
):
    command = RegisterAgentCommand(team_id, str(definition_path))

    registry.register(actor, command)

    with pytest.raises(AgentAlreadyExistsError):
        registry.register(actor, command)


def test_non_member_cannot_register_agent(
    registry,
    tenant_id,
    team_id,
    definition_path,
):
    unauthorized_actor = ActorContext(
        user_id=uuid4(),
        tenant_id=tenant_id,
        subject="unauthorized",
        teams=(),
    )

    with pytest.raises(AccessDeniedError):
        registry.register(
            unauthorized_actor,
            RegisterAgentCommand(team_id, str(definition_path)),
        )
