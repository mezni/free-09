from uuid import uuid4

from agent_platform.registry.application.use_cases import CreateAgent, CreateAgentCommand
from agent_platform.registry.domain.enums import AgentStatus
from agent_platform.registry.domain.identity import TenantId
from tests.registry.fakes import InMemoryAgentRepository


def test_create_agent_use_case_persists_draft_through_port() -> None:
    repository = InMemoryAgentRepository()
    use_case = CreateAgent(repository)
    command = CreateAgentCommand(
        tenant_id=TenantId(uuid4()),
        owner_id="subject-abc",
        name="Documentation Agent",
        description="Creates technical documentation.",
    )

    created = use_case.execute(command)

    assert created.status is AgentStatus.DRAFT
    assert repository.get(created.id) == created
