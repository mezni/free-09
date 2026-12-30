from dataclasses import dataclass

from agent_platform.registry.application.ports import AgentRepository
from agent_platform.registry.domain.agent import Agent
from agent_platform.registry.domain.identity import TenantId


@dataclass(frozen=True, slots=True)
class CreateAgentCommand:
    """Tenant and owner must come from trusted server-side identity context."""

    tenant_id: TenantId
    owner_id: str
    name: str
    description: str = ""


class CreateAgent:
    def __init__(self, repository: AgentRepository) -> None:
        self._repository = repository

    def execute(self, command: CreateAgentCommand) -> Agent:
        agent = Agent.create(
            tenant_id=command.tenant_id,
            owner_id=command.owner_id,
            name=command.name,
            description=command.description,
        )
        self._repository.add(agent)
        return agent
