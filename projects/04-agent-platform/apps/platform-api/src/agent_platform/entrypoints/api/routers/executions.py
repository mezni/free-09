from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from agent_platform.modules.policy.domain.exceptions import AuthorizationError

router = APIRouter(prefix="/executions", tags=["Executions"])


class InvocationRequest(BaseModel):
    agent: str = "code-review-agent"
    code: str = Field(min_length=1, max_length=100_000)
    user: str = "demo-developer"


@router.post("")
async def invoke_agent(payload: InvocationRequest, request: Request) -> dict:
    try:
        return request.app.state.container.invoke_agent.execute(
            agent_name=payload.agent,
            code=payload.code,
            user=payload.user,
        )
    except AuthorizationError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/{execution_id}")
async def get_execution(execution_id: str, request: Request) -> dict:
    try:
        record = request.app.state.container.audit.get(execution_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return {
        "executionId": record.execution_id,
        "createdAt": record.created_at,
        "agent": record.agent,
        "status": record.status,
        "standardsVersion": record.standards_version,
        "result": record.result,
    }
