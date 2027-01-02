"""Integration tests for the GitHub integration API endpoints."""

import httpx
import pytest

from api.core.config import settings


@pytest.mark.asyncio
async def test_list_repositories_endpoint(github_api_client):
    """GET /repositories returns the projected repository list."""
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(
            200,
            json=[
                {
                    "name": "api",
                    "full_name": "acme/api",
                    "private": True,
                    "html_url": "https://github.com/acme/api",
                }
            ],
        )

    response = (await github_api_client(handler)).get(
        "/integrations/github/repositories"
    )

    assert response.status_code == 200
    assert response.json() == [
        {
            "name": "api",
            "full_name": "acme/api",
            "private": True,
            "url": "https://github.com/acme/api",
        }
    ]
    assert len(requests) == 1
    assert requests[0].url.path == "/user/repos"


@pytest.mark.asyncio
async def test_list_issues_endpoint(github_api_client):
    """GET issues forwards owner/repo and the open state filter."""
    issues = [{"number": 12, "title": "Improve docs"}]
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=issues)

    response = (await github_api_client(handler)).get(
        "/integrations/github/repositories/acme/api/issues"
    )

    assert response.status_code == 200
    assert response.json() == issues
    assert requests[0].url.path == "/repos/acme/api/issues"
    assert requests[0].url.params["state"] == "open"


@pytest.mark.asyncio
@pytest.mark.parametrize("status_code", [401, 403, 500])
async def test_github_upstream_errors_return_502(github_api_client, status_code):
    """Upstream GitHub failures are converted into a generic 502."""
    handler = lambda request: httpx.Response(
        status_code, json={"message": "sensitive upstream detail"}
    )

    response = (await github_api_client(handler)).get(
        "/integrations/github/repositories"
    )

    assert response.status_code == 502
    assert response.json()["detail"] == "GitHub API request failed"
    assert "sensitive upstream detail" not in response.text


def test_missing_github_token_returns_503(client, monkeypatch):
    """Without a configured token, the endpoint returns 503 before calling GitHub."""
    monkeypatch.setattr(settings, "github_token", None)

    response = client.get("/integrations/github/repositories")

    assert response.status_code == 503
    assert response.json()["detail"] == "GitHub token not configured"
