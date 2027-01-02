"""Security/permission tests for the GitHub integration."""

import httpx
import pytest
from fastapi.routing import APIRoute

from api.core.config import settings
from api.modules.agents.router import require_team_member
from api.modules.integrations import router as github_router_module
from api.modules.integrations.router import router as github_router
from api.modules.teams.router import get_current_user_id

GITHUB_PERMISSIONS_GATE_REASON = (
    "GitHub routes have no identity or team-membership dependency; "
    "add authorization before exposing multi-tenant GitHub access"
)


def _dependency_calls(dependant):
    """Yield every callable in a FastAPI dependency graph."""
    for sub_dependant in dependant.dependencies:
        yield sub_dependant.call
        yield from _dependency_calls(sub_dependant)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("operation", "expected_path"),
    [
        ("list_repositories", "/user/repos"),
        ("list_issues", "/repos/acme/api/issues"),
        ("read_file", "/repos/acme/api/contents/README.md"),
    ],
)
async def test_bearer_token_and_api_headers_are_sent(
    github_service, operation, expected_path
):
    """Every GitHub call carries the configured token and API headers."""
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=[])

    service = await github_service(handler)
    args = ("acme", "api", "README.md") if operation == "read_file" else ("acme", "api")
    if operation == "list_repositories":
        await service.list_repositories()
    else:
        await getattr(service, operation)(*args)

    assert len(requests) == 1
    request = requests[0]
    assert request.url.host == "api.github.com"
    assert request.url.path == expected_path
    assert request.headers["Authorization"] == "Bearer ghp_test_token"
    assert request.headers["Accept"] == "application/vnd.github+json"
    assert request.headers["X-GitHub-Api-Version"] == "2022-11-28"


@pytest.mark.asyncio
async def test_configured_token_is_used(github_service):
    """The token passed to the connector is the one sent to GitHub."""
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=[])

    await (await github_service(handler, token="ghp_scoped_token")).list_repositories()

    assert requests[0].headers["Authorization"] == "Bearer ghp_scoped_token"


def test_unconfigured_token_never_instantiates_connector(client, monkeypatch):
    """No GitHub client is created (and no request can be sent) without a token."""
    monkeypatch.setattr(settings, "github_token", None)

    def fail_if_called(*args, **kwargs):
        pytest.fail("GitHubConnector must not be created without a token")

    monkeypatch.setattr(github_router_module, "GitHubConnector", fail_if_called)

    assert client.get("/integrations/github/repositories").status_code == 503


@pytest.mark.asyncio
async def test_upstream_error_does_not_leak_token(github_api_client):
    """A GitHub error response never exposes the bearer token to API callers."""
    token = "ghp_super_secret_token"

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            403,
            json={"message": f"denied for {request.headers['Authorization']}"},
        )

    response = (await github_api_client(handler, token=token)).get(
        "/integrations/github/repositories"
    )

    assert response.status_code == 502
    assert token not in response.text


@pytest.mark.xfail(strict=True, reason=GITHUB_PERMISSIONS_GATE_REASON)
def test_github_routes_require_authenticated_user():
    """Production gate: every GitHub route must resolve the caller's identity."""
    routes = [r for r in github_router.routes if isinstance(r, APIRoute)]
    assert routes
    for route in routes:
        assert get_current_user_id in list(_dependency_calls(route.dependant)), (
            route.path
        )


@pytest.mark.xfail(strict=True, reason=GITHUB_PERMISSIONS_GATE_REASON)
def test_github_routes_enforce_team_membership():
    """Production gate: every GitHub route must check team membership."""
    routes = [r for r in github_router.routes if isinstance(r, APIRoute)]
    assert routes
    for route in routes:
        assert require_team_member in list(_dependency_calls(route.dependant)), (
            route.path
        )
