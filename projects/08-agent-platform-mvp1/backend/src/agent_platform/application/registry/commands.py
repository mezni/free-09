from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class RegisterAgentCommand:
    team_id: UUID
    definition_path: str


@dataclass(frozen=True, slots=True)
class RegisterAgentVersionCommand:
    agent_id: UUID
    definition_path: str


@dataclass(frozen=True, slots=True)
class ChangeAgentStatusCommand:
    agent_id: UUID
    action: str
