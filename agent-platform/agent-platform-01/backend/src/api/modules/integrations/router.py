from fastapi import APIRouter, Depends, HTTPException

from api.core.config import settings
from api.modules.integrations.connectors.github import (
    GitHubConnector,
)
from api.modules.integrations.service import GitHubService

router = APIRouter(
    prefix="/integrations/github",
    tags=["GitHub Integration"],
)


def get_github_service():
    if not settings.github_token:
        raise HTTPException(503, "GitHub token not configured")

    connector = GitHubConnector(settings.github_token)
    return GitHubService(connector)


@router.get("/repositories")
async def list_repositories(
    service: GitHubService = Depends(get_github_service),
):
    try:
        return await service.list_repositories()
    except Exception:
        raise HTTPException(502, "GitHub API request failed")


@router.get("/repositories/{owner}/{repo}/issues")
async def list_issues(
    owner: str,
    repo: str,
    service: GitHubService = Depends(get_github_service),
):
    try:
        return await service.list_issues(owner, repo)
    except Exception:
        raise HTTPException(502, "GitHub API request failed")
