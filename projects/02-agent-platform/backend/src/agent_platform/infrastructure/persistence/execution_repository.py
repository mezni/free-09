from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from agent_platform.application.models.execution_record import ExecutionRecord
from agent_platform.application.ports.execution_repository import (
    ExecutionRepository,
)
from agent_platform.infrastructure.persistence.models import ExecutionModel


class SqlAlchemyExecutionRepository(ExecutionRepository):
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def save(self, record: ExecutionRecord) -> ExecutionRecord:
        with self._session_factory() as session:
            model = session.get(ExecutionModel, record.id)

            if model is None:
                model = ExecutionModel(id=record.id)
                session.add(model)

            model.agent_name = record.agent_name
            model.agent_version = record.agent_version
            model.requested_by = record.requested_by
            model.status = record.status
            model.input_payload = record.input_payload
            model.result = record.result
            model.error_message = record.error_message

            session.commit()
            session.refresh(model)

            return self._to_record(model)

    def get_by_id(self, execution_id: UUID) -> ExecutionRecord | None:
        with self._session_factory() as session:
            statement = select(ExecutionModel).where(ExecutionModel.id == execution_id)
            model = session.scalar(statement)

            if model is None:
                return None

            return self._to_record(model)

    @staticmethod
    def _to_record(model: ExecutionModel) -> ExecutionRecord:
        return ExecutionRecord(
            id=model.id,
            agent_name=model.agent_name,
            agent_version=model.agent_version,
            requested_by=model.requested_by,
            status=model.status,
            input_payload=model.input_payload,
            result=model.result,
            error_message=model.error_message,
            created_at=model.created_at,
        )
