"""Security tests for cross-team agent isolation."""

import pytest

from api.modules.agents.repo import AgentRepository
from api.modules.agents.service import AgentService


@pytest.mark.asyncio
async def test_create_agent_in_foreign_team_is_forbidden(
    client_as, owner_user, other_user, owner_team, async_db_session
):
    """A non-member cannot create an agent in another team."""
    response = client_as(other_user.id).post(
        f"/teams/{owner_team.id}/agents/",
        json={"name": "Intruder", "instructions": "Answer politely."},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Access denied"
    assert await AgentRepository(async_db_session).list_by_team(owner_team.id) == []


def test_list_agents_in_foreign_team_is_forbidden(
    client_as, owner_user, other_user, owner_team
):
    """A non-member cannot list another team's agents or see their names."""
    client_as(owner_user.id).post(
        f"/teams/{owner_team.id}/agents/",
        json={"name": "Secret Assistant", "instructions": "Answer politely."},
    )

    response = client_as(other_user.id).get(f"/teams/{owner_team.id}/agents/")

    assert response.status_code == 403
    assert "Secret Assistant" not in response.text


def test_create_agent_in_unknown_team_is_forbidden(client_as, owner_user):
    """Membership is checked before creation even for a non-existent team."""
    response = client_as(owner_user.id).post(
        "/teams/999999/agents/",
        json={"name": "Assistant", "instructions": "Answer politely."},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Access denied"


def test_list_agents_in_unknown_team_is_forbidden(client_as, owner_user):
    """Membership is checked before reading even for a non-existent team."""
    response = client_as(owner_user.id).get("/teams/999999/agents/")

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_agent_and_version_cannot_be_read_from_another_team(
    async_db_session, owner_team, other_team
):
    """Service-level reads enforce team scoping on agents and their versions."""
    repo = AgentRepository(async_db_session)
    service = AgentService(repo)
    agent = await service.create_agent(
        owner_team.id,
        {
            "name": "Assistant",
            "instructions": "Answer politely.",
            "model": "gpt-4.1",
            "allowed_tools": [],
        },
    )

    with pytest.raises(PermissionError, match="Agent not found"):
        await service.get_agent(agent.id, other_team.id)

    with pytest.raises(PermissionError, match="Agent not found"):
        await service.get_agent_version(agent.id, 1, other_team.id)

    assert await repo.list_by_team(owner_team.id) == [agent]
    assert await repo.list_by_team(other_team.id) == []
