from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from api.core.database import get_db
from api.modules.teams.repo import TeamRepository
from api.modules.teams.service import TeamService

router = APIRouter(prefix="/teams", tags=["Teams"])


class CreateTeamRequest(BaseModel):
    name: str = Field(min_length=2, max_length=150)


# MVP temporaire : remplacer par get_current_user
# lorsque l'authentification JWT sera implémentée.
async def get_current_user_id() -> int:
    return 1


def get_service(db: AsyncSession = Depends(get_db)):
    return TeamService(TeamRepository(db))


@router.post("/")
async def create_team(
    data: CreateTeamRequest,
    user_id: int = Depends(get_current_user_id),
    service: TeamService = Depends(get_service),
):
    try:
        team = await service.create_team(data.name, user_id)

        return {
            "id": team.id,
            "name": team.name,
        }

    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.get("/")
async def list_teams(
    user_id: int = Depends(get_current_user_id),
    service: TeamService = Depends(get_service),
):
    teams = await service.get_user_teams(user_id)

    return [{"id": team.id, "name": team.name} for team in teams]


@router.get("/{team_id}")
async def get_team(
    team_id: int,
    user_id: int = Depends(get_current_user_id),
    service: TeamService = Depends(get_service),
):
    try:
        team = await service.get_team(team_id, user_id)

        return {"id": team.id, "name": team.name}

    except PermissionError:
        raise HTTPException(403, "Access denied")
