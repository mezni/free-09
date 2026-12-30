from uuid import UUID, uuid4

import pytest

from agent_platform.application.executions.commands import (
    CreateExecutionCommand,
)
from agent_platform.application.executions.queries import (
    GetExecutionQuery,
    ListExecutionsQuery,
)
from agent_platform.application.executions.service import (
    AgentNotExecutableError,
    ExecutionNotFoundError,
    ExecutionService,
)
from agent_platform.authorization.context import ActorContext, TeamAccess
from agent_platform.authorization.enums import Permission
from agent_platform.domain.entities import Agent, AgentVersion, Execution
from agent_platform.domain.enums import AgentStatus, ExecutionStatus
from agent_platform.infrastructure.messaging.memory.execution_queue import (
    InMemoryExecutionQueue,
)
from agent_platform.infrastructure.persistence.memory.agent_repository import (
    InMemoryAgentRepository,
)
from agent_platform.infrastructure.persistence.memory.execution_repository import (
    InMemoryExecutionRepository,
)

TENANT_ID = uuid4()
TEAM_ID = uuid4()
USER_ID = uuid4()
AGENT_ID = uuid4()
VERSION_ID = uuid4()


def make_actor(
    *,
    tenant_id: UUID = TENANT_ID,
    user_id: UUID = USER_ID,
    team_id: UUID = TEAM_ID,
    permissions: set[str] | None = None,
) -> ActorContext:
    return ActorContext(
        user_id=user_id,
        tenant_id=tenant_id,
        subject="local|test-user",
        teams=(
            TeamAccess(
                team_id=team_id,
                permissions=frozenset(
                    permissions
                    if permissions is not None
                    else {
                        Permission.EXECUTION_CREATE.value,
                        Permission.EXECUTION_READ.value,
                    }
                ),
            ),
        ),
    )


def make_agent(
    *,
    tenant_id: UUID = TENANT_ID,
    team_id: UUID = TEAM_ID,
    agent_id: UUID = AGENT_ID,
    status: AgentStatus = AgentStatus.ACTIVE,
) -> Agent:
    return Agent(
        id=agent_id,
        tenant_id=tenant_id,
        team_id=team_id,
        owner_id=USER_ID,
        name="Code Review",
        slug="code-review",
        description="Reviews source code.",
        status=status,
    )


def make_version(
    agent_id: UUID = AGENT_ID,
    version_id: UUID = VERSION_ID,
) -> AgentVersion:
    return AgentVersion(
        id=version_id,
        agent_id=agent_id,
        version="1.0.0",
        definition_hash="a" * 64,
        created_by=USER_ID,
    )


@pytest.fixture
def repositories():
    agents = InMemoryAgentRepository()
    executions = InMemoryExecutionRepository()

    agent = make_agent()
    version = make_version()

    agents.add(agent)
    agents.add_version(version)

    return agents, executions, agent, version


@pytest.fixture
def service(repositories, execution_queue):
    agents, executions, _, _ = repositories
    return ExecutionService(agents, executions, execution_queue=execution_queue)


def test_create_execution_success(service, repositories):
    _, execution_repository, agent, version = repositories
    actor = make_actor()

    execution = service.create(
        actor,
        CreateExecutionCommand(
            agent_id=agent.id,
            agent_version_id=version.id,
            task="Review the insurance contracts API.",
        ),
    )

    assert execution.status.value == "queued"
    assert execution.tenant_id == actor.tenant_id
    assert execution.team_id == agent.team_id
    assert execution.agent_id == agent.id
    assert execution.agent_version_id == version.id
    assert execution.requested_by == actor.user_id

    persisted = execution_repository.get_by_id(
        actor.tenant_id,
        execution.id,
    )
    assert persisted is execution


def test_create_execution_requires_permission(service, repositories):
    _, _, agent, version = repositories
    actor = make_actor(
        permissions={Permission.EXECUTION_READ.value},
    )

    with pytest.raises(ExecutionNotFoundError):
        service.create(
            actor,
            CreateExecutionCommand(
                agent_id=agent.id,
                agent_version_id=version.id,
                task="Review the insurance contracts API.",
            ),
        )


def test_create_execution_rejects_non_member(service, repositories):
    _, _, agent, version = repositories
    actor = make_actor(team_id=uuid4())

    with pytest.raises(ExecutionNotFoundError):
        service.create(
            actor,
            CreateExecutionCommand(
                agent_id=agent.id,
                agent_version_id=version.id,
                task="Review the insurance contracts API.",
            ),
        )


def test_create_execution_rejects_disabled_agent(repositories):
    agents, executions, _, version = repositories
    disabled_agent = make_agent(status=AgentStatus.DISABLED)

    # Replace the original test agent with a disabled one.
    # Use a fresh repository to avoid duplicate IDs.
    agents = InMemoryAgentRepository()
    agents.add(disabled_agent)
    agents.add_version(version)

    service = ExecutionService(agents, executions)

    with pytest.raises(AgentNotExecutableError):
        service.create(
            make_actor(),
            CreateExecutionCommand(
                agent_id=disabled_agent.id,
                agent_version_id=version.id,
                task="Review the insurance contracts API.",
            ),
        )


def test_create_execution_rejects_unknown_version(service, repositories):
    _, _, agent, _ = repositories

    with pytest.raises(ExecutionNotFoundError):
        service.create(
            make_actor(),
            CreateExecutionCommand(
                agent_id=agent.id,
                agent_version_id=uuid4(),
                task="Review the insurance contracts API.",
            ),
        )


def test_create_execution_rejects_agent_from_another_tenant(
    service,
    repositories,
):
    _, _, agent, version = repositories
    actor = make_actor(tenant_id=uuid4())

    with pytest.raises(ExecutionNotFoundError):
        service.create(
            actor,
            CreateExecutionCommand(
                agent_id=agent.id,
                agent_version_id=version.id,
                task="Review the insurance contracts API.",
            ),
        )


def test_get_execution_success(service, repositories):
    _, execution_repository, agent, version = repositories
    actor = make_actor()

    execution = Execution(
        task="Review the insurance contracts API.",
        tenant_id=actor.tenant_id,
        team_id=agent.team_id,
        agent_id=agent.id,
        agent_version_id=version.id,
        requested_by=actor.user_id,
    )
    execution_repository.add(execution)

    result = service.get(
        actor,
        GetExecutionQuery(execution_id=execution.id),
    )

    assert result.id == execution.id


def test_get_execution_rejects_another_tenant(service, repositories):
    _, execution_repository, agent, version = repositories

    execution = Execution(
        task="Review the insurance contracts API.",
        tenant_id=TENANT_ID,
        team_id=agent.team_id,
        agent_id=agent.id,
        agent_version_id=version.id,
        requested_by=USER_ID,
    )
    execution_repository.add(execution)

    actor = make_actor(tenant_id=uuid4())

    with pytest.raises(ExecutionNotFoundError):
        service.get(
            actor,
            GetExecutionQuery(execution_id=execution.id),
        )


def test_get_execution_requires_read_permission(service, repositories):
    _, execution_repository, agent, version = repositories

    execution = Execution(
        task="Review the insurance contracts API.",
        tenant_id=TENANT_ID,
        team_id=agent.team_id,
        agent_id=agent.id,
        agent_version_id=version.id,
        requested_by=USER_ID,
    )
    execution_repository.add(execution)

    actor = make_actor(
        permissions={Permission.EXECUTION_CREATE.value},
    )

    with pytest.raises(ExecutionNotFoundError):
        service.get(
            actor,
            GetExecutionQuery(execution_id=execution.id),
        )


def test_list_executions_returns_authorized_team_records(
    service,
    repositories,
):
    _, execution_repository, agent, version = repositories
    actor = make_actor()

    execution = Execution(
        task="Review the insurance contracts API.",
        tenant_id=TENANT_ID,
        team_id=agent.team_id,
        agent_id=agent.id,
        agent_version_id=version.id,
        requested_by=USER_ID,
    )
    execution_repository.add(execution)

    results = service.list(actor, ListExecutionsQuery())

    assert len(results) == 1
    assert results[0].id == execution.id


def test_list_executions_returns_empty_without_read_permission(
    service,
    repositories,
):
    _, execution_repository, agent, version = repositories

    execution_repository.add(
        Execution(
            tenant_id=TENANT_ID,
            team_id=agent.team_id,
            agent_id=agent.id,
            agent_version_id=version.id,
            requested_by=USER_ID,
            task="Review the insurance contracts API.",
        )
    )

    actor = make_actor(
        permissions={Permission.EXECUTION_CREATE.value},
    )

    results = service.list(actor, ListExecutionsQuery())

    assert results == []


@pytest.fixture
def actor():
    return make_actor()


@pytest.fixture
def execution_queue():
    return InMemoryExecutionQueue()


@pytest.fixture
def execution_repository(repositories):
    return repositories[1]


@pytest.fixture
def create_command():
    return CreateExecutionCommand(
        agent_id=AGENT_ID,
        agent_version_id=VERSION_ID,
        task="Review the insurance contracts API.",
    )


def test_create_execution_publishes_queue_message(
    service,
    execution_queue,
    create_command,
    actor,
):
    execution = service.create(
        actor=actor,
        command=create_command,
    )

    assert execution.status == ExecutionStatus.QUEUED
    assert execution_queue.pending_count == 1

    delivery = execution_queue.receive(timeout_seconds=0.1)

    assert delivery is not None
    assert delivery.message.execution_id == execution.id
    assert delivery.message.tenant_id == execution.tenant_id


def test_execution_is_persisted_before_dispatch(
    service,
    execution_repository,
    execution_queue,
    create_command,
    actor,
):
    execution = service.create(
        actor=actor,
        command=create_command,
    )

    persisted = execution_repository.get_by_id(
        tenant_id=execution.tenant_id,
        execution_id=execution.id,
    )

    assert persisted is not None
    assert persisted.id == execution.id
    assert execution_queue.pending_count == 1
