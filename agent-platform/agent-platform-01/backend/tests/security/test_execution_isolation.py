"""Security tests for cross-team execution isolation."""

import pytest
from fastapi.routing import APIRoute

from api.modules.agents.router import require_team_member
from api.modules.executions.queue import complete_execution
from api.modules.executions.repo import ExecutionRepository
from api.modules.executions.router import router as executions_router
from api.modules.teams.router import get_current_user_id

EXECUTION_AUTH_GATE_REASON = (
    "Execution routes have no identity or team-membership dependency; "
    "add authorization and validate that agent_id belongs to team_id "
    "before multi-tenant use"
)


def _dependency_calls(dependant):
    """Yield every callable in a FastAPI dependency graph."""
    for sub_dependant in dependant.dependencies:
        yield sub_dependant.call
        yield from _dependency_calls(sub_dependant)


@pytest.mark.asyncio
async def test_executions_store_their_own_team_id(
    client, clean_execution_queue, async_db_session
):
    """Each execution is persisted with the team_id supplied at creation."""
    first = client.post(
        "/executions/",
        json={"agent_id": 1, "team_id": 10, "prompt": "Team A prompt"},
    ).json()
    second = client.post(
        "/executions/",
        json={"agent_id": 2, "team_id": 20, "prompt": "Team B prompt"},
    ).json()
    complete_execution()
    complete_execution()

    repo = ExecutionRepository(async_db_session)
    assert (await repo.get_by_id(first["id"])).team_id == 10
    assert (await repo.get_by_id(second["id"])).team_id == 20


@pytest.mark.asyncio
async def test_status_update_of_one_team_does_not_affect_another(
    client, clean_execution_queue, async_db_session
):
    """Completing one team's execution leaves another team's execution pending."""
    first = client.post(
        "/executions/",
        json={"agent_id": 1, "team_id": 10, "prompt": "Team A prompt"},
    ).json()
    second = client.post(
        "/executions/",
        json={"agent_id": 2, "team_id": 20, "prompt": "Team B prompt"},
    ).json()
    complete_execution()
    complete_execution()

    repo = ExecutionRepository(async_db_session)
    await repo.update_status(first["id"], "completed", "Team A result")

    assert client.get(f"/executions/{first['id']}").json()["result"] == "Team A result"
    second_response = client.get(f"/executions/{second['id']}").json()
    assert second_response["status"] == "pending"
    assert second_response["result"] is None


def test_unknown_execution_does_not_expose_other_teams_data(client):
    """Looking up a non-existent id returns a generic 404."""
    response = client.get("/executions/999999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Execution not found"}


@pytest.mark.xfail(strict=True, reason=EXECUTION_AUTH_GATE_REASON)
def test_execution_routes_require_authenticated_user():
    """Production gate: every execution route must resolve the caller's identity."""
    routes = [r for r in executions_router.routes if isinstance(r, APIRoute)]
    assert routes
    for route in routes:
        assert get_current_user_id in list(_dependency_calls(route.dependant)), (
            route.path
        )


@pytest.mark.xfail(strict=True, reason=EXECUTION_AUTH_GATE_REASON)
def test_execution_routes_enforce_team_membership():
    """Production gate: creation and reads must validate team membership."""
    routes = [r for r in executions_router.routes if isinstance(r, APIRoute)]
    assert routes
    for route in routes:
        assert require_team_member in list(_dependency_calls(route.dependant)), (
            route.path
        )
