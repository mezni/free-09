from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from agent_platform.api.dependencies import (
    get_agent_service,
    get_execution_service,
)
from agent_platform.api.schemas.execution import (
    ExecuteAgentRequest,
    ExecutionResponse,
    to_execution_response,
)
from agent_platform.application.services.agent_service import AgentService
from agent_platform.application.services.execution_service import (
    ExecutionService,
)

router = APIRouter(tags=["executions"])


@router.post(
    "/api/v1/agents/{name}/executions",
    response_model=ExecutionResponse,
    status_code=status.HTTP_201_CREATED,
)
def execute_agent(
    name: str,
    request: ExecuteAgentRequest,
    agent_service: AgentService = Depends(get_agent_service),
    execution_service: ExecutionService = Depends(get_execution_service),
) -> ExecutionResponse:
    try:
        agent = agent_service.get_agent(name)
    except KeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent '{name}' was not found.",
        ) from exc

    execution = execution_service.execute(
        agent=agent,
        input_payload=request.input,
        requested_by=request.requested_by,
    )

    return to_execution_response(execution)


@router.get(
    "/api/v1/executions/{execution_id}",
    response_model=ExecutionResponse,
)
def get_execution(
    execution_id: UUID,
    service: ExecutionService = Depends(get_execution_service),
) -> ExecutionResponse:
    try:
        execution = service.get_execution(execution_id)
    except KeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return to_execution_response(execution)
