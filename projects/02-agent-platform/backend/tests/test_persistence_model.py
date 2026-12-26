from uuid import uuid4

from agent_platform.infrastructure.persistence.database import Base
from agent_platform.infrastructure.persistence.models import ExecutionModel
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session


def test_execution_model_can_be_persisted() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)

    execution_id = uuid4()

    with Session(engine) as session:
        execution = ExecutionModel(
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
        )

        session.add(execution)
        session.commit()

    with Session(engine) as session:
        saved = session.scalar(select(ExecutionModel).where(ExecutionModel.id == execution_id))

        assert saved is not None
        assert saved.agent_name == "code-review-agent"
        assert saved.status == "succeeded"
        assert saved.input_payload == {"code": "print('hello')"}
        assert saved.result is not None
        assert saved.result["summary"] == "Review completed."

    engine.dispose()
