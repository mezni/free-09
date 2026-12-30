from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status

from agent_platform.api.dependencies import (
    get_current_actor,
    get_execution_service,
)
from agent_platform.api.schemas.executions import (
    CreateExecutionRequest,
    ExecutionResponse,
)
from agent_platform.application.executions.commands import (
    CreateExecutionCommand,
)
from agent_platform.application.executions.queries import (
    GetExecutionQuery,
    ListExecutionsQuery,
)
from agent_platform.application.executions.service import (
    AgentNotExecutableError,
    ExecutionNotFoundError,
    ExecutionService,
)
from agent_platform.application.runtime.exceptions import (
    ExecutionDispatchError,
)
from agent_platform.authorization import ActorContext

router = APIRouter(
    prefix="/executions",
    tags=["Executions"],
)


@router.post(
    "",
    response_model=ExecutionResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def create_execution(
    request: CreateExecutionRequest,
    actor: ActorContext = Depends(get_current_actor),
    service: ExecutionService = Depends(get_execution_service),
) -> ExecutionResponse:
    command = CreateExecutionCommand(
        agent_id=request.agent_id,
        agent_version_id=request.agent_version_id,
        task=request.task,
    )

    try:
        execution = service.create(
            actor=actor,
            command=command,
        )
    except ExecutionNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent or agent version not found.",
        ) from exc
    except AgentNotExecutableError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
    except ExecutionDispatchError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "message": str(exc),
                "execution_id": str(exc.execution_id),
                "execution_status": "queued",
            },
        ) from exc

    return ExecutionResponse.model_validate(execution)


@router.get(
    "",
    response_model=list[ExecutionResponse],
)
def list_executions(
    team_id: UUID | None = Query(default=None),
    actor: ActorContext = Depends(get_current_actor),
    service: ExecutionService = Depends(get_execution_service),
) -> list[ExecutionResponse]:
    executions = service.list(
        actor,
        ListExecutionsQuery(team_id=team_id),
    )

    return [ExecutionResponse.model_validate(execution) for execution in executions]


@router.get(
    "/{execution_id}",
    response_model=ExecutionResponse,
)
def get_execution(
    execution_id: UUID,
    actor: ActorContext = Depends(get_current_actor),
    service: ExecutionService = Depends(get_execution_service),
) -> ExecutionResponse:
    try:
        execution = service.get(
            actor,
            GetExecutionQuery(execution_id=execution_id),
        )
    except ExecutionNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Execution not found.",
        ) from exc

    return ExecutionResponse.model_validate(execution)
