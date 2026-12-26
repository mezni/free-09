from dataclasses import dataclass, field

from agent_platform.domain.enums import AgentStatus
from agent_platform.domain.exceptions import InvalidAgentDefinitionError
from agent_platform.domain.runtime import (
    AgentExecutionConfig,
    AgentRuntime,
)


@dataclass(frozen=True, slots=True)
class AgentCapability:
    name: str
    description: str = ""

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise InvalidAgentDefinitionError("Capability name cannot be empty.")


@dataclass(frozen=True, slots=True)
class AgentPermission:
    resource: str
    actions: frozenset[str] = field(default_factory=frozenset)

    def __post_init__(self) -> None:
        if not self.resource.strip():
            raise InvalidAgentDefinitionError("Permission resource cannot be empty.")

        if not self.actions:
            raise InvalidAgentDefinitionError("Permission must contain at least one action.")

        if any(not action.strip() for action in self.actions):
            raise InvalidAgentDefinitionError("Permission actions cannot be empty.")


@dataclass(frozen=True, slots=True)
class AgentDefinition:
    name: str
    version: str
    description: str
    owner: str
    runtime: AgentRuntime
    capabilities: tuple[AgentCapability, ...]
    requested_permissions: tuple[AgentPermission, ...]
    execution: AgentExecutionConfig = field(default_factory=AgentExecutionConfig)
    status: AgentStatus = AgentStatus.DRAFT
    tags: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        required_fields = {
            "name": self.name,
            "version": self.version,
            "owner": self.owner,
        }

        for field_name, value in required_fields.items():
            if not value.strip():
                raise InvalidAgentDefinitionError(f"Agent {field_name} cannot be empty.")

        if not self.capabilities:
            raise InvalidAgentDefinitionError("Agent must declare at least one capability.")

        capability_names = [capability.name for capability in self.capabilities]

        if len(capability_names) != len(set(capability_names)):
            raise InvalidAgentDefinitionError("Agent capabilities must be unique.")

    @property
    def identifier(self) -> str:
        return f"{self.name}:{self.version}"

    def has_capability(self, capability_name: str) -> bool:
        return any(capability.name == capability_name for capability in self.capabilities)

    def requests_permission(
        self,
        resource: str,
        action: str,
    ) -> bool:
        return any(
            permission.resource == resource and action in permission.actions
            for permission in self.requested_permissions
        )

    @property
    def is_invocable(self) -> bool:
        return self.status == AgentStatus.PUBLISHED
