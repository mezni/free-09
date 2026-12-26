from fastapi import APIRouter, Depends, HTTPException, status

from agent_platform.api.dependencies import get_agent_service
from agent_platform.api.schemas.agent import (
    AgentResponse,
    to_agent_response,
)
from agent_platform.application.services.agent_service import AgentService
from agent_platform.registry.exceptions import AgentNotFoundError

router = APIRouter(
    prefix="/api/v1/agents",
    tags=["agents"],
)


@router.get(
    "",
    response_model=list[AgentResponse],
)
def list_agents(
    service: AgentService = Depends(get_agent_service),
) -> list[AgentResponse]:
    return [to_agent_response(agent) for agent in service.list_agents()]


@router.get(
    "/{name}",
    response_model=AgentResponse,
)
def get_agent(
    name: str,
    service: AgentService = Depends(get_agent_service),
) -> AgentResponse:
    try:
        agent = service.get_agent(name)
    except (KeyError, AgentNotFoundError) as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent '{name}' was not found.",
        ) from exc

    return to_agent_response(agent)
