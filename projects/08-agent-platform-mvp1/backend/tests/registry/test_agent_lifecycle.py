import pytest

from agent_platform.application.registry.commands import (
    ChangeAgentStatusCommand,
    RegisterAgentCommand,
)
from agent_platform.application.registry.service import AgentNotFoundError
from agent_platform.authorization import AccessDeniedError, ActorContext, TeamAccess
from agent_platform.authorization.context import stable_id
from agent_platform.authorization.enums import Permission
from agent_platform.domain.enums import AgentStatus


def register(registry, actor, team_id, definition_path):
    return registry.register(
        actor,
        RegisterAgentCommand(team_id, str(definition_path)),
    )


def test_disable_agent(registry, actor, team_id, definition_path):
    agent = register(registry, actor, team_id, definition_path)

    lead = ActorContext(
        user_id=stable_id("user", "user-app-bob"),
        tenant_id=actor.tenant_id,
        subject="bob",
        teams=(
            TeamAccess(
                team_id,
                frozenset(
                    {
                        Permission.AGENT_READ.value,
                        Permission.AGENT_STATUS_CHANGE.value,
                    }
                ),
            ),
        ),
    )

    result = registry.change_status(
        lead,
        ChangeAgentStatusCommand(agent.id, "disable"),
    )

    assert result.status == AgentStatus.DISABLED


def test_archive_requires_archive_permission(
    registry,
    actor,
    team_id,
    definition_path,
):
    agent = register(registry, actor, team_id, definition_path)

    with pytest.raises(AccessDeniedError):
        registry.change_status(
            actor,
            ChangeAgentStatusCommand(agent.id, "archive"),
        )


def test_unknown_agent_cannot_be_disabled(registry, actor):
    with pytest.raises(AgentNotFoundError):
        registry.change_status(
            actor,
            ChangeAgentStatusCommand(__import__("uuid").uuid4(), "disable"),
        )
