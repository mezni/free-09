"""Integration tests for the Teams API endpoints."""

import pytest

from api.modules.teams.repo import TeamRepository


@pytest.mark.asyncio
async def test_create_team(client_as, owner_user, async_db_session):
    """Creating a team returns it and associates the creator as owner."""
    response = client_as(owner_user.id).post("/teams/", json={"name": "Platform"})

    assert response.status_code == 200
    assert response.json() == {"id": 1, "name": "Platform"}

    membership = await TeamRepository(async_db_session).is_member(1, owner_user.id)
    assert membership is not None
    assert membership.role == "owner"


def test_list_user_teams(client_as, owner_user, other_user):
    """GET /teams/ returns only the teams belonging to the current user."""
    client = client_as(owner_user.id)
    first = client.post("/teams/", json={"name": "Platform"}).json()
    second = client.post("/teams/", json={"name": "Mobile"}).json()

    client_as(other_user.id).post("/teams/", json={"name": "External"})

    response = client_as(owner_user.id).get("/teams/")

    assert response.status_code == 200
    assert response.json() == [first, second]


def test_get_own_team(client_as, owner_user):
    """A user can read a team they belong to."""
    client = client_as(owner_user.id)
    created = client.post("/teams/", json={"name": "Platform"}).json()

    response = client.get(f"/teams/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


def test_get_foreign_team_is_forbidden(client_as, owner_user, other_user):
    """Reading a team owned by another user returns 403."""
    created = client_as(owner_user.id).post("/teams/", json={"name": "Platform"}).json()

    response = client_as(other_user.id).get(f"/teams/{created['id']}")

    assert response.status_code == 403
    assert response.json()["detail"] == "Access denied"


def test_get_unknown_team_is_forbidden(client_as, owner_user):
    """A non-existent team is not readable (membership is checked first)."""
    response = client_as(owner_user.id).get("/teams/999999")

    assert response.status_code == 403
    assert response.json()["detail"] == "Access denied"


def test_create_team_validation(client_as, owner_user):
    """Invalid team names are rejected before reaching the service."""
    client = client_as(owner_user.id)

    assert client.post("/teams/", json={"name": "a"}).status_code == 422
    assert client.post("/teams/", json={"name": ""}).status_code == 422
