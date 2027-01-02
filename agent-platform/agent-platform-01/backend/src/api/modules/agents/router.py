from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from api.core.database import get_db
from api.modules.agents.repo import AgentRepository
from api.modules.agents.service import AgentService
from api.modules.teams.repo import TeamRepository
from api.modules.teams.router import get_current_user_id

router = APIRouter(prefix="/teams/{team_id}/agents", tags=["Agents"])


class CreateAgentRequest(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    description: str | None = None
    instructions: str = Field(min_length=1)
    model: str = "gpt-4.1"
    allowed_tools: list[str] = Field(default_factory=list)


async def require_team_member(
    team_id: int,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Reject requests when the current user is not a member of team_id."""
    membership = await TeamRepository(db).is_member(team_id, user_id)
    if not membership:
        raise HTTPException(403, "Access denied")


def get_service(db: AsyncSession = Depends(get_db)):
    return AgentService(AgentRepository(db))


@router.post("/")
async def create_agent(
    team_id: int,
    data: CreateAgentRequest,
    _member: None = Depends(require_team_member),
    service: AgentService = Depends(get_service),
):
    try:
        agent = await service.create_agent(
            team_id,
            data.model_dump(),
        )

        return {
            "id": agent.id,
            "name": agent.name,
            "team_id": agent.team_id,
            "version": agent.current_version,
        }

    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.get("/")
async def list_agents(
    team_id: int,
    _member: None = Depends(require_team_member),
    service: AgentService = Depends(get_service),
):
    agents = await service.list_agents(team_id)

    return [
        {
            "id": agent.id,
            "name": agent.name,
            "team_id": agent.team_id,
        }
        for agent in agents
    ]
