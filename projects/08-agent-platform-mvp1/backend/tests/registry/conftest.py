from pathlib import Path

import pytest

from agent_platform.application.registry.service import AgentRegistryService
from agent_platform.authorization import ActorContext, TeamAccess
from agent_platform.authorization.context import stable_id
from agent_platform.authorization.enums import Permission
from agent_platform.infrastructure.persistence.memory.agent_repository import (
    InMemoryAgentRepository,
)


@pytest.fixture
def tenant_id():
    return stable_id("tenant", "insurance-demo")


@pytest.fixture
def team_id():
    return stable_id("team", "app")


@pytest.fixture
def actor(tenant_id, team_id):
    return ActorContext(
        user_id=stable_id("user", "user-app-alice"),
        tenant_id=tenant_id,
        subject="alice",
        teams=(
            TeamAccess(
                team_id=team_id,
                permissions=frozenset(
                    {
                        Permission.AGENT_READ.value,
                        Permission.AGENT_REGISTER.value,
                        Permission.AGENT_VERSION_CREATE.value,
                    }
                ),
            ),
        ),
    )


@pytest.fixture
def repository():
    return InMemoryAgentRepository()


@pytest.fixture
def registry(repository):
    return AgentRegistryService(repository)


@pytest.fixture
def definition_path():
    return (
        Path(__file__).parents[3]
        / "environments"
        / "examples"
        / "agents"
        / "code-review"
        / "agent.yaml"
    )
