"""Unit tests for GitHubService and GitHubConnector using httpx.MockTransport."""

import httpx
import pytest


def _raw_repo(name: str, full_name: str, private: bool = True) -> dict:
    return {
        "id": 42,
        "name": name,
        "full_name": full_name,
        "private": private,
        "html_url": f"https://github.com/{full_name}",
        "stargazers_count": 7,
    }


@pytest.mark.asyncio
async def test_list_repositories_projects_expected_fields(github_service):
    """Service maps raw GitHub repositories to the expected public shape."""
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(
            200,
            json=[
                _raw_repo("api", "acme/api", private=True),
                _raw_repo("docs", "acme/docs", private=False),
            ],
        )

    result = await (await github_service(handler)).list_repositories()

    assert result == [
        {
            "name": "api",
            "full_name": "acme/api",
            "private": True,
            "url": "https://github.com/acme/api",
        },
        {
            "name": "docs",
            "full_name": "acme/docs",
            "private": False,
            "url": "https://github.com/acme/docs",
        },
    ]
    assert len(requests) == 1
    assert requests[0].method == "GET"
    assert requests[0].url.path == "/user/repos"


@pytest.mark.asyncio
async def test_list_repositories_when_empty(github_service):
    """An empty repository list is returned as-is."""
    result = await (
        await github_service(lambda request: httpx.Response(200, json=[]))
    ).list_repositories()
    assert result == []


@pytest.mark.asyncio
async def test_list_issues_requests_open_state(github_service):
    """Issues are fetched with state=open for the given owner/repo."""
    issues = [{"number": 1, "title": "Bug", "state": "open"}]
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=issues)

    result = await (await github_service(handler)).list_issues("acme", "api")

    assert result == issues
    assert requests[0].url.path == "/repos/acme/api/issues"
    assert requests[0].url.params["state"] == "open"


@pytest.mark.asyncio
async def test_read_file_returns_content(github_service):
    """Reading a file passes the nested path to the contents endpoint."""
    payload = {
        "name": "architecture.md",
        "path": "docs/architecture.md",
        "encoding": "base64",
        "content": "ZG9j",
    }
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=payload)

    result = await (await github_service(handler)).read_file(
        "acme", "api", "docs/architecture.md"
    )

    assert result == payload
    assert requests[0].url.path == "/repos/acme/api/contents/docs/architecture.md"


@pytest.mark.asyncio
async def test_get_repository(github_connector):
    """The connector fetches a single repository by owner and name."""
    repo = _raw_repo("api", "acme/api")
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=repo)

    result = await (await github_connector(handler)).get_repository("acme", "api")

    assert result == repo
    assert requests[0].url.path == "/repos/acme/api"


@pytest.mark.asyncio
@pytest.mark.parametrize("status_code", [401, 403, 404, 500])
async def test_http_errors_are_raised(github_service, status_code):
    """Non-2xx responses from GitHub raise httpx.HTTPStatusError."""
    service = await github_service(
        lambda request: httpx.Response(status_code, json={"message": "error"})
    )

    with pytest.raises(httpx.HTTPStatusError) as exc_info:
        await service.list_repositories()

    assert exc_info.value.response.status_code == status_code
