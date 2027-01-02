"""Unit tests for AgentService and AgentRepository."""

from unittest.mock import AsyncMock

import pytest
from sqlalchemy import select

from api.modules.agents.models import Agent, AgentVersion
from api.modules.agents.repo import AgentRepository
from api.modules.agents.service import AgentService


@pytest.fixture
def agent_data():
    def _data(**overrides):
        return {
            "name": "Assistant",
            "description": "Team helper",
            "instructions": "Answer politely.",
            "model": "gpt-4.1",
            "allowed_tools": ["search"],
            **overrides,
        }

    return _data


@pytest.fixture
def mock_repo():
    return AsyncMock(spec=AgentRepository)


@pytest.fixture
def service(mock_repo):
    return AgentService(mock_repo)


@pytest.mark.asyncio
async def test_create_agent_delegates_to_repo(service, mock_repo, agent_data):
    """Creating an agent passes the team id and payload to the repository."""
    agent = Agent(id=1, team_id=7, name="Assistant", current_version=1)
    mock_repo.create.return_value = agent
    data = agent_data()

    result = await service.create_agent(7, data)

    assert result is agent
    mock_repo.create.assert_awaited_once_with(7, data)


@pytest.mark.asyncio
@pytest.mark.parametrize("name", ["", "   ", "\t\n"])
async def test_create_agent_rejects_blank_name(service, mock_repo, agent_data, name):
    """An empty agent name raises ValueError before persistence."""
    with pytest.raises(ValueError, match="Agent name is required"):
        await service.create_agent(7, agent_data(name=name))

    mock_repo.create.assert_not_awaited()


@pytest.mark.asyncio
@pytest.mark.parametrize("instructions", ["", "   ", "\t\n"])
async def test_create_agent_requires_instructions(
    service, mock_repo, agent_data, instructions
):
    """Instructions are mandatory and cannot be blank."""
    with pytest.raises(ValueError, match="Instructions are required"):
        await service.create_agent(7, agent_data(instructions=instructions))

    mock_repo.create.assert_not_awaited()


@pytest.mark.asyncio
async def test_list_agents_scoped_to_team(service, mock_repo):
    """Listing agents delegates to the team-scoped repository query."""
    agents = [Agent(id=1, team_id=7, name="Assistant")]
    mock_repo.list_by_team.return_value = agents

    result = await service.list_agents(7)

    assert result == agents
    mock_repo.list_by_team.assert_awaited_once_with(7)


@pytest.mark.asyncio
async def test_get_agent_returns_agent_for_own_team(service, mock_repo):
    """A team member can retrieve an agent belonging to that team."""
    agent = Agent(id=1, team_id=7, name="Assistant")
    mock_repo.get_by_id.return_value = agent

    assert await service.get_agent(1, 7) is agent
    mock_repo.get_by_id.assert_awaited_once_with(1)


@pytest.mark.asyncio
async def test_get_agent_denies_agent_from_another_team(service, mock_repo):
    """An agent from a different team is treated as not found."""
    mock_repo.get_by_id.return_value = Agent(id=1, team_id=7, name="Assistant")

    with pytest.raises(PermissionError, match="Agent not found"):
        await service.get_agent(1, 9)


@pytest.mark.asyncio
async def test_get_agent_denies_unknown_agent(service, mock_repo):
    """A missing agent is treated as not found."""
    mock_repo.get_by_id.return_value = None

    with pytest.raises(PermissionError, match="Agent not found"):
        await service.get_agent(999, 7)


@pytest.mark.asyncio
async def test_get_agent_version_checks_team_before_reading_version(service, mock_repo):
    """Version reads never bypass the team scoping check."""
    mock_repo.get_by_id.return_value = Agent(id=1, team_id=7, name="Assistant")

    with pytest.raises(PermissionError, match="Agent not found"):
        await service.get_agent_version(1, 1, 9)

    mock_repo.get_version.assert_not_awaited()


@pytest.mark.asyncio
async def test_get_agent_version_returns_version_for_own_team(service, mock_repo):
    """The initial version is retrievable for an agent of the given team."""
    version = AgentVersion(id=1, agent_id=1, version=1, instructions="Be helpful.")
    mock_repo.get_by_id.return_value = Agent(id=1, team_id=7, name="Assistant")
    mock_repo.get_version.return_value = version

    assert await service.get_agent_version(1, 1, 7) is version
    mock_repo.get_version.assert_awaited_once_with(1, 1)


@pytest.mark.asyncio
async def test_get_agent_version_unknown_raises_value_error(service, mock_repo):
    """Requesting a non-existent version raises ValueError."""
    mock_repo.get_by_id.return_value = Agent(id=1, team_id=7, name="Assistant")
    mock_repo.get_version.return_value = None

    with pytest.raises(ValueError, match="Agent version not found"):
        await service.get_agent_version(1, 2, 7)


@pytest.mark.asyncio
async def test_repository_create_attaches_agent_to_team_and_creates_version_one(
    async_db_session, owner_team, agent_data
):
    """Creation links the agent to its team and automatically writes version 1."""
    repo = AgentRepository(async_db_session)

    agent = await repo.create(owner_team.id, agent_data())

    assert agent.team_id == owner_team.id
    assert agent.current_version == 1

    versions = (
        (
            await async_db_session.execute(
                select(AgentVersion).where(AgentVersion.agent_id == agent.id)
            )
        )
        .scalars()
        .all()
    )

    assert len(versions) == 1
    assert versions[0].version == 1
    assert versions[0].instructions == "Answer politely."
    assert versions[0].model == "gpt-4.1"


@pytest.mark.asyncio
async def test_allowed_tools_are_recorded_on_initial_version(
    async_db_session, owner_team, agent_data
):
    """Allowed tools passed at creation are persisted on version 1."""
    service = AgentService(AgentRepository(async_db_session))

    agent = await service.create_agent(
        owner_team.id, agent_data(allowed_tools=["search", "http"])
    )

    version = await AgentRepository(async_db_session).get_version(agent.id, 1)
    assert version is not None
    assert version.allowed_tools == ["search", "http"]
