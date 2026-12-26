from dataclasses import dataclass

from agent_platform.domain.exceptions import InvalidAgentDefinitionError


@dataclass(frozen=True, slots=True)
class AgentRuntime:
    type: str
    version: str
    entrypoint: str

    def __post_init__(self) -> None:
        if not self.type.strip():
            raise InvalidAgentDefinitionError("Runtime type cannot be empty.")

        if not self.version.strip():
            raise InvalidAgentDefinitionError("Runtime version cannot be empty.")

        if not self.entrypoint.strip():
            raise InvalidAgentDefinitionError("Runtime entrypoint cannot be empty.")

        if self.entrypoint.startswith("/"):
            raise InvalidAgentDefinitionError("Runtime entrypoint must be relative.")


@dataclass(frozen=True, slots=True)
class AgentExecutionConfig:
    timeout_seconds: int = 30

    def __post_init__(self) -> None:
        if not 1 <= self.timeout_seconds <= 300:
            raise InvalidAgentDefinitionError(
                "Execution timeout must be between 1 and 300 seconds."
            )
