from fastapi import APIRouter, HTTPException, Request

from agent_platform.modules.teams.schemas import TeamDetail, TeamSummary

router = APIRouter(prefix="/teams", tags=["teams"])


@router.get("", response_model=list[TeamSummary])
def list_teams(request: Request):
    return request.app.state.teams_service.list_teams()


@router.get("/{team_id}", response_model=TeamDetail)
def get_team(team_id: str, request: Request):
    team = request.app.state.teams_service.get_team(team_id)
    if team is None:
        raise HTTPException(status_code=404, detail=f"Team '{team_id}' not found")
    return team
