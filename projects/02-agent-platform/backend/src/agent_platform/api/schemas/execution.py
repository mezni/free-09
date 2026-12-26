from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from agent_platform.domain.execution import AgentExecution


class FindingResponse(BaseModel):
    rule_id: str
    message: str
    severity: str
    file_path: str | None = None
    line_number: int | None = None
    recommendation: str | None = None


class AgentResultResponse(BaseModel):
    status: str
    summary: str
    findings: list[FindingResponse]
    metadata: dict[str, Any]


class ExecutionResponse(BaseModel):
    id: UUID
    agent_name: str
    agent_version: str
    requested_by: str
    status: str
    result: AgentResultResponse | None = None
    error_message: str | None = None
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class ExecuteAgentRequest(BaseModel):
    input: dict[str, Any]
    requested_by: str = "local-user"


def to_execution_response(
    execution: AgentExecution,
) -> ExecutionResponse:
    result_response = None

    if execution.result is not None:
        result_response = AgentResultResponse(
            status=execution.result.status,
            summary=execution.result.summary,
            findings=[
                FindingResponse(
                    rule_id=finding.rule_id,
                    message=finding.message,
                    severity=finding.severity.value,
                    file_path=finding.file_path,
                    line_number=finding.line_number,
                    recommendation=finding.recommendation,
                )
                for finding in execution.result.findings
            ],
            metadata=execution.result.metadata,
        )

    return ExecutionResponse(
        id=execution.id,
        agent_name=execution.agent_name,
        agent_version=execution.agent_version,
        requested_by=execution.requested_by,
        status=execution.status.value,
        result=result_response,
        error_message=execution.error_message,
    )
