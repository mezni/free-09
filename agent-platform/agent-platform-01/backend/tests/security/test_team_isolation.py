"""Security tests for multi-tenant team isolation."""

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from api.modules.teams.models import TeamMember
from api.modules.teams.repo import TeamRepository


@pytest.mark.asyncio
async def test_foreign_user_has_no_membership(
    client_as, owner_user, other_user, async_db_session
):
    """Creating a team grants membership only to its creator."""
    created = (
        client_as(owner_user.id).post("/teams/", json={"name": "Secret Team"}).json()
    )

    repo = TeamRepository(async_db_session)
    assert await repo.is_member(created["id"], owner_user.id) is not None
    assert await repo.is_member(created["id"], other_user.id) is None


def test_foreign_team_access_is_denied_without_leaking_data(
    client_as, owner_user, other_user
):
    """A user cannot read another user's team or see its name in the error."""
    created = (
        client_as(owner_user.id).post("/teams/", json={"name": "Secret Team"}).json()
    )

    response = client_as(other_user.id).get(f"/teams/{created['id']}")

    assert response.status_code == 403
    assert "Secret Team" not in response.text
    assert "name" not in response.json()


def test_team_list_never_contains_foreign_teams(client_as, owner_user, other_user):
    """Listing teams exposes only memberships of the authenticated user."""
    client_as(owner_user.id).post("/teams/", json={"name": "Owner Team"})
    foreign = (
        client_as(other_user.id).post("/teams/", json={"name": "Foreign Team"}).json()
    )

    response = client_as(owner_user.id).get("/teams/")

    assert response.status_code == 200
    assert foreign not in response.json()
    assert all(team["name"] != "Foreign Team" for team in response.json())


@pytest.mark.asyncio
async def test_duplicate_membership_grant_is_rejected(
    async_db_session, owner_user, create_user
):
    """The unique (team_id, user_id) constraint blocks a second membership grant."""
    team = await TeamRepository(async_db_session).create("Platform", owner_user.id)
    someone_else = await create_user("member@example.com")

    async_db_session.add(
        TeamMember(team_id=team.id, user_id=someone_else.id, role="member")
    )
    await async_db_session.commit()

    rows = (
        (
            await async_db_session.execute(
                select(TeamMember).where(TeamMember.team_id == team.id)
            )
        )
        .scalars()
        .all()
    )
    assert len(rows) == 2

    async_db_session.add(
        TeamMember(team_id=team.id, user_id=someone_else.id, role="owner")
    )
    with pytest.raises(IntegrityError):
        await async_db_session.commit()

    await async_db_session.rollback()
