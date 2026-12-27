from fastapi import APIRouter, Request

router = APIRouter(prefix="/agents", tags=["Agents"])


@router.get("")
async def list_agents(request: Request) -> list[dict]:
    return request.app.state.container.list_agents.execute()
