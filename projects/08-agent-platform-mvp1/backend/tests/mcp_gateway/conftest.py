from dataclasses import dataclass
from pathlib import Path

import pytest
from mcp.server import MCPServer

from agent_platform.application.executions.service import ExecutionService
from agent_platform.application.registry.service import AgentRegistryService
from agent_platform.authorization import ActorContext, AuthorizationService
from agent_platform.authorization.context import stable_id
from agent_platform.domain.entities import Agent, AgentVersion
from agent_platform.identity.local_provider import LocalIdentityProvider
from agent_platform.identity.service import IdentityService
from agent_platform.infrastructure.mcp.actor_resolver import (
    DevelopmentActorResolver,
)
from agent_platform.infrastructure.mcp.server import create_mcp_server
from agent_platform.infrastructure.messaging.memory.execution_queue import (
    InMemoryExecutionQueue,
)
from agent_platform.infrastructure.persistence.memory.agent_repository import (
    InMemoryAgentRepository,
)
from agent_platform.infrastructure.persistence.memory.execution_repository import (
    InMemoryExecutionRepository,
)


@dataclass
class MCPIntegrationEnvironment:
    identity_service: IdentityService
    authorization: AuthorizationService
    agent_repository: InMemoryAgentRepository
    execution_repository: InMemoryExecutionRepository
    execution_service: ExecutionService
    registry_service: AgentRegistryService
    app_agent: Agent
    app_version: AgentVersion
    bi_agent: Agent
    bi_version: AgentVersion

    def actor(self, subject: str) -> ActorContext:
        identity = self.identity_service.resolve_identity(subject)
        return ActorContext.from_identity(identity)

    def server(self, subject: str) -> MCPServer:
        resolver = DevelopmentActorResolver(
            identity_service=self.identity_service,
            subject=subject,
            environment="development",
        )
        return create_mcp_server(
            registry_service=self.registry_service,
            execution_service=self.execution_service,
            actor_resolver=resolver,
        )


@pytest.fixture
def mcp_environment() -> MCPIntegrationEnvironment:
    project_root = Path(__file__).resolve().parents[3]
    identity_dir = (
        project_root / "environments" / "clients" / "insurance-demo" / "identity"
    )

    identity_service = IdentityService(LocalIdentityProvider(identity_dir=identity_dir))
    authorization = AuthorizationService()

    agent_repository = InMemoryAgentRepository()
    execution_repository = InMemoryExecutionRepository()
    execution_queue = InMemoryExecutionQueue()

    app_team_id = stable_id("team", "app")
    bi_team_id = stable_id("team", "bi")
    tenant_id = stable_id("tenant", "insurance-demo")
    alice_id = stable_id("user", "user-app-alice")
    charlie_id = stable_id("user", "user-bi-charlie")

    app_agent = Agent(
        tenant_id=tenant_id,
        team_id=app_team_id,
        owner_id=alice_id,
        name="App Code Review",
        slug="app-code-review",
        description="Reviews application code.",
    )
    app_version = AgentVersion(
        agent_id=app_agent.id,
        version="1.0.0",
        definition_hash="a" * 64,
        created_by=alice_id,
    )

    bi_agent = Agent(
        tenant_id=tenant_id,
        team_id=bi_team_id,
        owner_id=charlie_id,
        name="BI Data Quality",
        slug="bi-data-quality",
        description="Analyzes BI data quality.",
    )
    bi_version = AgentVersion(
        agent_id=bi_agent.id,
        version="1.0.0",
        definition_hash="b" * 64,
        created_by=charlie_id,
    )

    for agent, version in (
        (app_agent, app_version),
        (bi_agent, bi_version),
    ):
        agent_repository.add(agent)
        agent_repository.add_version(version)

    registry_service = AgentRegistryService(
        repository=agent_repository,
        authorization=authorization,
    )
    execution_service = ExecutionService(
        agent_repository=agent_repository,
        execution_repository=execution_repository,
        authorization=authorization,
        execution_queue=execution_queue,
    )

    return MCPIntegrationEnvironment(
        identity_service=identity_service,
        authorization=authorization,
        agent_repository=agent_repository,
        execution_repository=execution_repository,
        execution_service=execution_service,
        registry_service=registry_service,
        app_agent=app_agent,
        app_version=app_version,
        bi_agent=bi_agent,
        bi_version=bi_version,
    )
