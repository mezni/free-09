from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from agent_platform.infrastructure.db.models import AgentRecord
from agent_platform.registry.application.ports import AgentRepository
from agent_platform.registry.domain.agent import Agent
from agent_platform.registry.domain.enums import AgentStatus
from agent_platform.registry.domain.identity import AgentId, TenantId
from agent_platform.registry.domain.value_objects import AgentDescription, AgentName


class SqlAlchemyAgentRepository(AgentRepository):
    """Repository adapter. Call methods only inside a tenant-scoped transaction."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, agent: Agent) -> None:
        self._session.add(
            AgentRecord(
                id=agent.id.value,
                tenant_id=agent.tenant_id.value,
                owner_id=agent.owner_id,
                name=agent.name.value,
                description=agent.description.value,
                status=agent.status.value,
                created_at=agent.created_at,
                updated_at=agent.updated_at,
            )
        )
        self._session.flush()

    def get(self, agent_id: AgentId) -> Agent | None:
        record = self._session.scalar(select(AgentRecord).where(AgentRecord.id == agent_id.value))
        if record is None:
            return None
        return self._to_domain(record)

    def list_for_tenant(self) -> list[Agent]:
        records = self._session.scalars(
            select(AgentRecord).order_by(AgentRecord.created_at, AgentRecord.id)
        ).all()
        return [self._to_domain(record) for record in records]

    @staticmethod
    def _to_domain(record: AgentRecord) -> Agent:
        return Agent(
            id=AgentId(UUID(str(record.id))),
            tenant_id=TenantId(UUID(str(record.tenant_id))),
            owner_id=record.owner_id,
            name=AgentName(record.name),
            description=AgentDescription(record.description),
            status=AgentStatus(record.status),
            created_at=record.created_at,
            updated_at=record.updated_at,
        )
