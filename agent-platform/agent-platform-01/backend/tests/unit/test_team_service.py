"""Unit tests for TeamService and TeamRepository."""

from unittest.mock import AsyncMock

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from api.modules.teams.models import Team, TeamMember
from api.modules.teams.repo import TeamRepository
from api.modules.teams.service import TeamService


@pytest.fixture
def mock_repo():
    return AsyncMock(spec=TeamRepository)


@pytest.fixture
def service(mock_repo):
    return TeamService(mock_repo)


@pytest.mark.asyncio
async def test_create_team(service, mock_repo):
    """Creating a team delegates to the repository with name and creator id."""
    team = Team(id=1, name="Platform")
    mock_repo.create.return_value = team

    result = await service.create_team("Platform", 42)

    assert result is team
    mock_repo.create.assert_awaited_once_with("Platform", 42)


@pytest.mark.asyncio
async def test_create_team_strips_name(service, mock_repo):
    """Team names are trimmed before persistence."""
    mock_repo.create.return_value = Team(id=1, name="Platform")

    await service.create_team("  Platform  ", 42)

    mock_repo.create.assert_awaited_once_with("Platform", 42)


@pytest.mark.asyncio
@pytest.mark.parametrize("name", ["", "   ", "\n\t"])
async def test_create_team_rejects_empty_name(service, mock_repo, name):
    """An empty or whitespace-only team name raises ValueError."""
    with pytest.raises(ValueError, match="Team name cannot be empty"):
        await service.create_team(name, 42)

    mock_repo.create.assert_not_awaited()


@pytest.mark.asyncio
async def test_get_user_teams_delegates_to_repo(service, mock_repo):
    """Listing teams returns only the teams from the repository for that user."""
    teams = [Team(id=1, name="Platform")]
    mock_repo.get_user_teams.return_value = teams

    result = await service.get_user_teams(42)

    assert result == teams
    mock_repo.get_user_teams.assert_awaited_once_with(42)


@pytest.mark.asyncio
async def test_get_team_allows_member(service, mock_repo):
    """A member can retrieve a team by id."""
    team = Team(id=1, name="Platform")
    mock_repo.is_member.return_value = TeamMember(team_id=1, user_id=42, role="owner")
    mock_repo.get_by_id.return_value = team

    result = await service.get_team(1, 42)

    assert result is team
    mock_repo.is_member.assert_awaited_once_with(1, 42)
    mock_repo.get_by_id.assert_awaited_once_with(1)


@pytest.mark.asyncio
async def test_get_team_denies_non_member(service, mock_repo):
    """A non-member cannot retrieve a team and the team is never loaded."""
    mock_repo.is_member.return_value = None

    with pytest.raises(PermissionError, match="Access denied"):
        await service.get_team(1, 42)

    mock_repo.get_by_id.assert_not_awaited()


@pytest.mark.asyncio
async def test_creator_is_automatically_associated_as_owner(
    async_db_session, owner_user
):
    """Creating a team creates a single TeamMember row with role='owner'."""
    service = TeamService(TeamRepository(async_db_session))

    team = await service.create_team("Platform", owner_user.id)

    memberships = (
        (
            await async_db_session.execute(
                select(TeamMember).where(TeamMember.team_id == team.id)
            )
        )
        .scalars()
        .all()
    )

    assert len(memberships) == 1
    assert memberships[0].user_id == owner_user.id
    assert memberships[0].role == "owner"


@pytest.mark.asyncio
async def test_team_membership_is_unique_per_user_and_team(
    async_db_session, owner_user
):
    """The (team_id, user_id) unique constraint prevents duplicate membership."""
    service = TeamService(TeamRepository(async_db_session))
    team = await service.create_team("Platform", owner_user.id)

    async_db_session.add(
        TeamMember(team_id=team.id, user_id=owner_user.id, role="member")
    )

    with pytest.raises(IntegrityError):
        await async_db_session.commit()

    await async_db_session.rollback()
