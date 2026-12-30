from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from agent_platform.domain.enums import AgentStatus, ExecutionStatus


class MCPRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class ListAgentsRequest(MCPRequest):
    team_id: UUID | None = None


class GetAgentRequest(MCPRequest):
    agent_id: UUID


class InvokeAgentRequest(MCPRequest):
    agent_id: UUID
    agent_version_id: UUID

    # User task to be processed by the selected agent.
    task: str = Field(min_length=1, max_length=10_000)

    @field_validator("task")
    @classmethod
    def validate_task(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Task cannot be blank")
        return value.strip()


class GetExecutionRequest(MCPRequest):
    execution_id: UUID


class AgentSummary(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: UUID
    name: str
    slug: str
    description: str
    status: AgentStatus
    team_id: UUID


class AgentDetails(AgentSummary):
    owner_id: UUID
    created_at: datetime
    updated_at: datetime


class ExecutionSubmission(BaseModel):
    model_config = ConfigDict(frozen=True)

    execution_id: UUID
    status: ExecutionStatus


class ExecutionDetails(ExecutionSubmission):
    agent_id: UUID
    agent_version_id: UUID
    team_id: UUID
    requested_by: UUID
    created_at: datetime
    started_at: datetime | None = None
    completed_at: datetime | None = None
    failure_reason: str | None = None
    output: str | None = None
