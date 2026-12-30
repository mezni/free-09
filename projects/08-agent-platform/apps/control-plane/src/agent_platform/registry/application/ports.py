from typing import Protocol

from agent_platform.registry.domain.agent import Agent
from agent_platform.registry.domain.identity import AgentId


class AgentRepository(Protocol):
    """Outbound port; implementations belong to infrastructure."""

    def add(self, agent: Agent) -> None: ...

    def get(self, agent_id: AgentId) -> Agent | None: ...
