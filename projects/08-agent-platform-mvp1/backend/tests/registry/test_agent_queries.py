from uuid import uuid4

import pytest

from agent_platform.application.registry.commands import RegisterAgentCommand
from agent_platform.application.registry.queries import (
    GetAgentQuery,
    ListAgentsQuery,
    ListAgentVersionsQuery,
)
from agent_platform.application.registry.service import AgentNotFoundError
from agent_platform.authorization import AccessDeniedError, ActorContext, TeamAccess


def register(registry, actor, team_id, definition_path):
    return registry.register(
        actor,
        RegisterAgentCommand(team_id, str(definition_path)),
    )


def test_get_agent(registry, actor, team_id, definition_path):
    agent = register(registry, actor, team_id, definition_path)

    result = registry.get(actor, GetAgentQuery(agent.id))

    assert result.id == agent.id


def test_get_agent_from_another_tenant_is_not_found(
    registry,
    actor,
    team_id,
    definition_path,
):
    agent = register(registry, actor, team_id, definition_path)

    other_tenant_actor = ActorContext(
        user_id=uuid4(),
        tenant_id=uuid4(),
        subject="other-tenant-user",
        teams=(),
    )

    with pytest.raises(AgentNotFoundError):
        registry.get(other_tenant_actor, GetAgentQuery(agent.id))


def test_list_agents_is_tenant_scoped(
    registry,
    actor,
    team_id,
    definition_path,
):
    register(registry, actor, team_id, definition_path)

    assert len(registry.list(actor, ListAgentsQuery())) == 1

    other_tenant_actor = ActorContext(
        user_id=uuid4(),
        tenant_id=uuid4(),
        subject="other-tenant-user",
        teams=(),
    )
    assert registry.list(other_tenant_actor, ListAgentsQuery()) == []


def test_list_agents_can_be_team_scoped(
    registry,
    actor,
    team_id,
    definition_path,
):
    register(registry, actor, team_id, definition_path)

    assert len(registry.list(actor, ListAgentsQuery(team_id))) == 1

    with pytest.raises(AccessDeniedError):
        registry.list(actor, ListAgentsQuery(uuid4()))


def test_list_agent_versions(registry, actor, team_id, definition_path):
    agent = register(registry, actor, team_id, definition_path)

    versions = registry.list_versions(
        actor,
        ListAgentVersionsQuery(agent.id),
    )

    assert len(versions) == 1
    assert versions[0].version == "1.0.0"


def test_user_without_read_permission_cannot_read_agent(
    registry,
    actor,
    tenant_id,
    team_id,
    definition_path,
):
    agent = register(registry, actor, team_id, definition_path)

    read_only_denied_actor = ActorContext(
        user_id=uuid4(),
        tenant_id=tenant_id,
        subject="no-read-permission",
        teams=(
            # Membership alone is insufficient.
            TeamAccess(team_id, frozenset()),
        ),
    )

    with pytest.raises(AgentNotFoundError):
        registry.get(read_only_denied_actor, GetAgentQuery(agent.id))
