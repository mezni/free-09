from uuid import uuid4

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from agent_platform.domain.entities import Execution
from agent_platform.domain.enums import ExecutionStatus
from agent_platform.infrastructure.persistence.sqlalchemy.base import Base
from agent_platform.infrastructure.persistence.sqlalchemy.execution_repository import (
    PostgresExecutionRepository,
)


def create_test_repository():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(engine)

    session_factory = sessionmaker(
        bind=engine,
        expire_on_commit=False,
    )

    return engine, PostgresExecutionRepository(session_factory)


def make_execution(
    tenant_id=None,
    team_id=None,
) -> Execution:
    return Execution(
        tenant_id=tenant_id or uuid4(),
        team_id=team_id or uuid4(),
        agent_id=uuid4(),
        agent_version_id=uuid4(),
        requested_by=uuid4(),
        task="Test execution task",
    )


def test_add_and_get_execution():
    engine, repository = create_test_repository()

    try:
        execution = make_execution()

        repository.add(execution)

        result = repository.get_by_id(
            execution.tenant_id,
            execution.id,
        )

        assert result is not None
        assert result.id == execution.id
        assert result.tenant_id == execution.tenant_id
        assert result.team_id == execution.team_id
        assert result.agent_id == execution.agent_id
        assert result.agent_version_id == execution.agent_version_id
        assert result.requested_by == execution.requested_by
        assert result.status == ExecutionStatus.QUEUED
    finally:
        engine.dispose()


def test_get_execution_enforces_tenant_scope():
    engine, repository = create_test_repository()

    try:
        execution = make_execution()
        repository.add(execution)

        result = repository.get_by_id(
            uuid4(),
            execution.id,
        )

        assert result is None
    finally:
        engine.dispose()


def test_list_executions_enforces_tenant_and_team_scope():
    engine, repository = create_test_repository()

    try:
        tenant_id = uuid4()
        team_a = uuid4()
        team_b = uuid4()

        execution_a = make_execution(tenant_id, team_a)
        execution_b = make_execution(tenant_id, team_b)
        execution_other_tenant = make_execution(uuid4(), team_a)

        repository.add(execution_a)
        repository.add(execution_b)
        repository.add(execution_other_tenant)

        results = repository.list_by_scope(
            tenant_id,
            frozenset({team_a}),
        )

        assert len(results) == 1
        assert results[0].id == execution_a.id
    finally:
        engine.dispose()


def test_list_executions_returns_empty_for_empty_team_scope():
    engine, repository = create_test_repository()

    try:
        execution = make_execution()
        repository.add(execution)

        results = repository.list_by_scope(
            execution.tenant_id,
            frozenset(),
        )

        assert results == []
    finally:
        engine.dispose()


def test_execution_lifecycle_fields_are_persisted():
    engine, repository = create_test_repository()

    try:
        execution = make_execution()
        execution.start()
        execution.fail("Test failure")

        repository.add(execution)

        result = repository.get_by_id(
            execution.tenant_id,
            execution.id,
        )

        assert result is not None
        assert result.status == ExecutionStatus.FAILED
        assert result.started_at is not None
        assert result.completed_at is not None
        assert result.failure_reason == "Test failure"
    finally:
        engine.dispose()
