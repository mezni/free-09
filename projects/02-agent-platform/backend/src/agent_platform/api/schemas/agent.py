from pydantic import BaseModel, ConfigDict

from agent_platform.domain.agent import AgentDefinition


class AgentRuntimeResponse(BaseModel):
    type: str
    version: str
    entrypoint: str


class AgentCapabilityResponse(BaseModel):
    name: str
    description: str


class AgentPermissionResponse(BaseModel):
    resource: str
    actions: list[str]


class AgentResponse(BaseModel):
    name: str
    version: str
    description: str
    owner: str
    status: str
    tags: list[str]
    runtime: AgentRuntimeResponse
    capabilities: list[AgentCapabilityResponse]
    requested_permissions: list[AgentPermissionResponse]
    timeout_seconds: int

    model_config = ConfigDict(from_attributes=True)


def to_agent_response(agent: AgentDefinition) -> AgentResponse:
    return AgentResponse(
        name=agent.name,
        version=agent.version,
        description=agent.description,
        owner=agent.owner,
        status=agent.status.value,
        tags=list(agent.tags),
        runtime=AgentRuntimeResponse(
            type=agent.runtime.type,
            version=agent.runtime.version,
            entrypoint=agent.runtime.entrypoint,
        ),
        capabilities=[
            AgentCapabilityResponse(
                name=capability.name,
                description=capability.description,
            )
            for capability in agent.capabilities
        ],
        requested_permissions=[
            AgentPermissionResponse(
                resource=permission.resource,
                actions=sorted(permission.actions),
            )
            for permission in agent.requested_permissions
        ],
        timeout_seconds=agent.execution.timeout_seconds,
    )
