from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from api.core.database import get_db
from api.modules.executions.repo import ExecutionRepository
from api.modules.executions.service import ExecutionService

router = APIRouter(prefix="/executions", tags=["Executions"])


class CreateExecutionRequest(BaseModel):
    agent_id: int
    team_id: int
    prompt: str = Field(min_length=1)


def get_service(db: AsyncSession = Depends(get_db)):
    return ExecutionService(ExecutionRepository(db))


@router.post("/")
async def create_execution(
    data: CreateExecutionRequest,
    service: ExecutionService = Depends(get_service),
):
    execution = await service.create_execution(
        agent_id=data.agent_id,
        team_id=data.team_id,
        prompt=data.prompt,
        config_snapshot={},
    )

    return {
        "id": execution.id,
        "status": execution.status,
    }


@router.get("/{execution_id}")
async def get_execution(
    execution_id: int,
    service: ExecutionService = Depends(get_service),
):
    execution = await service.get_execution(execution_id)

    if not execution:
        raise HTTPException(404, "Execution not found")

    return {
        "id": execution.id,
        "status": execution.status,
        "result": execution.result,
    }
