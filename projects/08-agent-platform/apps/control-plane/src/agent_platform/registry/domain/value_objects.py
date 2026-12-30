from dataclasses import dataclass

from agent_platform.registry.domain.exceptions import (
    InvalidAgentDescriptionError,
    InvalidAgentNameError,
)


@dataclass(frozen=True, slots=True)
class AgentName:
    value: str

    def __post_init__(self) -> None:
        normalized = self.value.strip()
        if not normalized:
            raise InvalidAgentNameError("Agent name must not be empty.")
        if len(normalized) > 100:
            raise InvalidAgentNameError("Agent name must be 100 characters or fewer.")
        object.__setattr__(self, "value", normalized)


@dataclass(frozen=True, slots=True)
class AgentDescription:
    value: str

    def __post_init__(self) -> None:
        normalized = self.value.strip()
        if len(normalized) > 2_000:
            raise InvalidAgentDescriptionError(
                "Agent description must be 2000 characters or fewer."
            )
        object.__setattr__(self, "value", normalized)
