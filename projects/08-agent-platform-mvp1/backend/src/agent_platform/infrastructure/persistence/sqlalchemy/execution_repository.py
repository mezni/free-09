from collections.abc import Callable
from datetime import UTC, datetime
from uuid import UUID

from agent_platform.domain.entities import Execution
from agent_platform.domain.enums import ExecutionStatus
from agent_platform.domain.repositories import ExecutionRepository
from agent_platform.infrastructure.persistence.sqlalchemy.execution_model import (
    ExecutionModel,
)
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy import CheckConstraint, DateTime, Index, String, Text, Uuid


class PostgresExecutionRepository(ExecutionRepository):
    def __init__(
        self,
        session_factory: Callable[[], Session],
    ) -> None:
        self._session_factory = session_factory

    def add(self, execution: Execution) -> None:
        with self._session_factory() as session:
            model = ExecutionModel(
                id=execution.id,
                tenant_id=execution.tenant_id,
                team_id=execution.team_id,
                agent_id=execution.agent_id,
                agent_version_id=execution.agent_version_id,
                requested_by=execution.requested_by,
                task=execution.task,
                status=execution.status.value,
                created_at=execution.created_at,
                started_at=execution.started_at,
                completed_at=execution.completed_at,
                failure_reason=execution.failure_reason,
                output=execution.output,
            )

            session.add(model)
            session.commit()

    def get_by_id(
        self,
        tenant_id: UUID,
        execution_id: UUID,
    ) -> Execution | None:
        with self._session_factory() as session:
            statement = select(ExecutionModel).where(
                ExecutionModel.id == execution_id,
                ExecutionModel.tenant_id == tenant_id,
            )

            model = session.scalar(statement)

            return self._to_domain(model) if model is not None else None

    def list_by_scope(
        self,
        tenant_id: UUID,
        team_ids: frozenset[UUID],
    ) -> list[Execution]:
        if not team_ids:
            return []

        with self._session_factory() as session:
            statement = (
                select(ExecutionModel)
                .where(
                    ExecutionModel.tenant_id == tenant_id,
                    ExecutionModel.team_id.in_(team_ids),
                )
                .order_by(ExecutionModel.created_at.desc())
            )

            models = session.scalars(statement).all()

            return [self._to_domain(model) for model in models]

    @staticmethod
    def _to_domain(model: ExecutionModel) -> Execution:
        # SQLite-based tests may return naive datetimes. PostgreSQL
        # timezone-aware columns return aware datetimes.
        created_at = PostgresExecutionRepository._ensure_aware(model.created_at)

        return Execution(
            id=model.id,
            tenant_id=model.tenant_id,
            team_id=model.team_id,
            agent_id=model.agent_id,
            agent_version_id=model.agent_version_id,
            requested_by=model.requested_by,
            task=model.task,
            status=ExecutionStatus(model.status),
            created_at=created_at,
            started_at=PostgresExecutionRepository._ensure_optional_aware(
                model.started_at
            ),
            completed_at=PostgresExecutionRepository._ensure_optional_aware(
                model.completed_at
            ),
            failure_reason=model.failure_reason,
            output=model.output,
        )

    @staticmethod
    def _ensure_aware(value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value

    def update(self, execution: Execution) -> None:
        with self._session_factory() as session:
            statement = select(ExecutionModel).where(
                ExecutionModel.id == execution.id,
                ExecutionModel.tenant_id == execution.tenant_id,
            )

            model = session.scalar(statement)

            if model is None:
                raise ValueError("Execution does not exist")

            model.status = execution.status.value
            model.started_at = execution.started_at
            model.completed_at = execution.completed_at
            model.failure_reason = execution.failure_reason
            model.output = execution.output

            session.commit()

    @staticmethod
    def _ensure_optional_aware(value: datetime | None) -> datetime | None:
        if value is None:
            return None
        return PostgresExecutionRepository._ensure_aware(value)
