from fastapi import APIRouter, HTTPException, Request

from agent_platform.modules.agents.schemas import AgentManifest

router = APIRouter(prefix="/agents", tags=["agents"])
teams_agents_router = APIRouter(prefix="/teams", tags=["teams"])


@router.get("", response_model=list[AgentManifest])
def list_agents(request: Request):
    return request.app.state.agent_registry_service.list_agents()


@router.get("/{agent_id}", response_model=AgentManifest)
def get_agent(agent_id: str, request: Request):
    agent = request.app.state.agent_registry_service.get_agent(agent_id)
    if agent is None:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent


@teams_agents_router.get("/{team_id}/agents", response_model=list[AgentManifest])
def list_team_agents(team_id: str, request: Request):
    agents = request.app.state.agent_registry_service.list_team_agents(team_id)
    if agents is None:
        raise HTTPException(status_code=404, detail="Team not found")
    return agents
