from uuid import uuid4

from agent_platform.application.models.execution_record import ExecutionRecord
from agent_platform.infrastructure.persistence.database import Base
from agent_platform.infrastructure.persistence.execution_repository import (
    SqlAlchemyExecutionRepository,
)
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


def test_save_and_retrieve_execution() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)

    session_factory = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )

    repository = SqlAlchemyExecutionRepository(session_factory)

    execution_id = uuid4()

    record = ExecutionRecord(
        id=execution_id,
        agent_name="code-review-agent",
        agent_version="1.0.0",
        requested_by="test-user",
        status="succeeded",
        input_payload={"code": "print('hello')"},
        result={
            "status": "succeeded",
            "summary": "Review completed.",
            "findings": [],
            "metadata": {"rules_checked": 2},
        },
        error_message=None,
        created_at=None,
    )

    saved = repository.save(record)

    assert saved.id == execution_id
    assert saved.created_at is not None

    retrieved = repository.get_by_id(execution_id)

    assert retrieved is not None
    assert retrieved.agent_name == "code-review-agent"
    assert retrieved.status == "succeeded"
    assert retrieved.input_payload == {"code": "print('hello')"}
    assert retrieved.result is not None
    assert retrieved.result["summary"] == "Review completed."

    engine.dispose()


def test_get_unknown_execution_returns_none() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)

    session_factory = sessionmaker(bind=engine)
    repository = SqlAlchemyExecutionRepository(session_factory)

    assert repository.get_by_id(uuid4()) is None

    engine.dispose()


def test_execution_survives_repository_recreation() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)

    session_factory = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )

    execution_id = uuid4()

    first_repository = SqlAlchemyExecutionRepository(session_factory)

    first_repository.save(
        ExecutionRecord(
            id=execution_id,
            agent_name="code-review-agent",
            agent_version="1.0.0",
            requested_by="test-user",
            status="succeeded",
            input_payload={"code": "print('hello')"},
            result={
                "status": "succeeded",
                "summary": "Review completed.",
                "findings": [],
                "metadata": {},
            },
            error_message=None,
            created_at=None,
        )
    )

    second_repository = SqlAlchemyExecutionRepository(session_factory)
    retrieved = second_repository.get_by_id(execution_id)

    assert retrieved is not None
    assert retrieved.id == execution_id
    assert retrieved.status == "succeeded"

    engine.dispose()
