from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from agent_platform.infrastructure.db.base import Base
from agent_platform.infrastructure.db.models import AgentRecord  # noqa: F401
from agent_platform.registry.domain.agent import Agent
from agent_platform.registry.domain.enums import AgentStatus
from agent_platform.registry.domain.identity import AgentId, TenantId
from agent_platform.registry.domain.value_objects import AgentDescription, AgentName
from agent_platform.registry.infrastructure.sqlalchemy_repository import (
    SqlAlchemyAgentRepository,
)


def test_repository_maps_domain_agent_to_database_and_back() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    tenant_id = TenantId(uuid4())
    now = datetime.now(UTC)
    agent = Agent(
        id=AgentId(uuid4()),
        tenant_id=tenant_id,
        owner_id="oidc-subject",
        name=AgentName("Build Agent"),
        description=AgentDescription("Builds things"),
        status=AgentStatus.DRAFT,
        created_at=now,
        updated_at=now,
    )

    with Session(engine) as session, session.begin():
        repository = SqlAlchemyAgentRepository(session)
        repository.add(agent)

    with Session(engine) as session:
        loaded = SqlAlchemyAgentRepository(session).get(agent.id)

    assert loaded == agent
    assert loaded is not None
    assert loaded.tenant_id == tenant_id

    engine.dispose()
