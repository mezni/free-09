import os
from collections.abc import Iterator
from uuid import uuid4

import pytest
from sqlalchemy import create_engine
from sqlalchemy.exc import DataError
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session, sessionmaker

from agent_platform.application.models.execution_record import ExecutionRecord
from agent_platform.infrastructure.persistence.database import Base
from agent_platform.infrastructure.persistence.execution_repository import (
    SqlAlchemyExecutionRepository,
)
from agent_platform.infrastructure.persistence.models import ExecutionModel


@pytest.fixture
def postgres_session_factory() -> Iterator[sessionmaker[Session]]:
    database_url = os.getenv("TEST_DATABASE_URL")

    if not database_url:
        pytest.skip("TEST_DATABASE_URL is not configured.")

    database_name = make_url(database_url).database

    if database_name != "agent_platform_test":
        pytest.fail("Integration tests require the dedicated 'agent_platform_test' database.")

    engine = create_engine(database_url, pool_pre_ping=True)

    # Safe only because the database name was explicitly checked above.
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    session_factory = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )

    yield session_factory

    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def postgres_repository(
    postgres_session_factory: sessionmaker[Session],
) -> SqlAlchemyExecutionRepository:
    return SqlAlchemyExecutionRepository(postgres_session_factory)


def make_record(
    *,
    status: str = "succeeded",
    error_message: str | None = None,
) -> ExecutionRecord:
    return ExecutionRecord(
        id=uuid4(),
        agent_name="code-review-agent",
        agent_version="1.0.0",
        requested_by="integration-test",
        status=status,
        input_payload={
            "code": "API_KEY = 'test-secret'",
            "file_path": "example.py",
        },
        result=(
            {
                "status": status,
                "summary": "Execution completed.",
                "findings": [],
                "metadata": {"rules_checked": 2},
            }
            if status == "succeeded"
            else None
        ),
        error_message=error_message,
        created_at=None,
    )


@pytest.mark.integration
def test_postgres_persists_successful_execution(
    postgres_repository: SqlAlchemyExecutionRepository,
) -> None:
    record = make_record()

    saved = postgres_repository.save(record)

    assert saved.id == record.id
    assert saved.status == "succeeded"
    assert saved.created_at is not None

    retrieved = postgres_repository.get_by_id(record.id)

    assert retrieved is not None
    assert retrieved.agent_name == "code-review-agent"
    assert retrieved.input_payload == record.input_payload
    assert retrieved.result is not None
    assert retrieved.result["summary"] == "Execution completed."


@pytest.mark.integration
def test_postgres_persists_failed_execution(
    postgres_repository: SqlAlchemyExecutionRepository,
) -> None:
    record = make_record(
        status="failed",
        error_message="Agent execution timed out.",
    )

    saved = postgres_repository.save(record)

    assert saved.status == "failed"
    assert saved.error_message == "Agent execution timed out."
    assert saved.created_at is not None

    retrieved = postgres_repository.get_by_id(record.id)

    assert retrieved is not None
    assert retrieved.status == "failed"
    assert retrieved.error_message == "Agent execution timed out."


@pytest.mark.integration
def test_execution_survives_repository_recreation(
    postgres_repository: SqlAlchemyExecutionRepository,
    postgres_session_factory: sessionmaker[Session],
) -> None:
    record = make_record()

    postgres_repository.save(record)

    # A new repository instance uses the same PostgreSQL database.
    new_repository = SqlAlchemyExecutionRepository(
        postgres_session_factory,
    )

    retrieved = new_repository.get_by_id(record.id)

    assert retrieved is not None
    assert retrieved.id == record.id


@pytest.mark.integration
def test_saving_existing_execution_updates_record(
    postgres_repository: SqlAlchemyExecutionRepository,
) -> None:
    record = make_record()

    postgres_repository.save(record)

    updated_record = ExecutionRecord(
        id=record.id,
        agent_name=record.agent_name,
        agent_version=record.agent_version,
        requested_by=record.requested_by,
        status="failed",
        input_payload=record.input_payload,
        result=None,
        error_message="Execution failed.",
        created_at=None,
    )

    saved = postgres_repository.save(updated_record)

    assert saved.status == "failed"
    assert saved.error_message == "Execution failed."

    retrieved = postgres_repository.get_by_id(record.id)

    assert retrieved is not None
    assert retrieved.status == "failed"


@pytest.mark.integration
def test_postgres_enforces_agent_name_length(
    postgres_repository: SqlAlchemyExecutionRepository,
) -> None:
    record = make_record()

    invalid_record = ExecutionRecord(
        id=record.id,
        agent_name="a" * 129,
        agent_version=record.agent_version,
        requested_by=record.requested_by,
        status=record.status,
        input_payload=record.input_payload,
        result=record.result,
        error_message=None,
        created_at=None,
    )

    with pytest.raises(DataError):
        postgres_repository.save(invalid_record)

    assert postgres_repository.get_by_id(record.id) is None


@pytest.mark.integration
def test_unknown_execution_returns_none(
    postgres_repository: SqlAlchemyExecutionRepository,
) -> None:
    assert postgres_repository.get_by_id(uuid4()) is None


@pytest.mark.integration
def test_database_transaction_rollback(
    postgres_repository: SqlAlchemyExecutionRepository,
    postgres_session_factory: sessionmaker[Session],
) -> None:
    record = make_record()

    with postgres_session_factory() as session:
        session.add(
            ExecutionModel(
                id=record.id,
                agent_name=record.agent_name,
                agent_version=record.agent_version,
                requested_by=record.requested_by,
                status=record.status,
                input_payload=record.input_payload,
                result=record.result,
                error_message=record.error_message,
            )
        )
        session.flush()
        session.rollback()

    assert postgres_repository.get_by_id(record.id) is None
