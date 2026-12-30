import re
from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4

from agent_platform.domain.entities.agent import utc_now
from agent_platform.domain.exceptions import InvalidAgentVersionError


@dataclass(frozen=True, slots=True)
class AgentVersion:
    agent_id: UUID
    version: str
    definition_hash: str
    created_by: UUID

    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=utc_now)

    def __post_init__(self) -> None:
        if not re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", self.version):
            raise InvalidAgentVersionError(
                "Agent version must use semantic versioning (for example 1.0.0)."
            )

        if not re.fullmatch(r"[a-fA-F0-9]{64}", self.definition_hash):
            raise InvalidAgentVersionError(
                "Definition hash must be a valid SHA-256 hexadecimal digest."
            )

        if self.created_at.tzinfo is None:
            raise InvalidAgentVersionError("Version timestamp must be timezone-aware.")
