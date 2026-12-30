from fastapi import APIRouter
from agent_platform.modules.identity.service import token
from agent_platform.modules.teams import repo as teams

router = APIRouter()


@router.get("/demo/tokens")  # démo seulement
def tokens():
    return {n: token(n) for n in teams.load()["users"]}
