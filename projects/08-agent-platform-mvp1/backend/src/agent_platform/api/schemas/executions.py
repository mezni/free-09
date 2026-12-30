from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from agent_platform.domain.enums import ExecutionStatus


class CreateExecutionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    agent_id: UUID
    agent_version_id: UUID
    task: str = Field(min_length=1, max_length=10_000)

    @field_validator("task")
    @classmethod
    def validate_task(cls, value: str) -> str:
        normalized = value.strip()

        if not normalized:
            raise ValueError("Task cannot be empty.")

        return normalized


class ExecutionResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        extra="forbid",
    )

    id: UUID
    agent_id: UUID
    agent_version_id: UUID
    status: ExecutionStatus
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None
    failure_reason: str | None
    output: str | None
