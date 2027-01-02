"""Integration tests for the Agents API endpoints."""

import pytest

from api.modules.agents.repo import AgentRepository


@pytest.mark.asyncio
async def test_create_agent(client_as, owner_user, owner_team, async_db_session):
    """Creating an agent returns it attached to its team at version 1."""
    payload = {
        "name": "Assistant",
        "description": "Team helper",
        "instructions": "Answer politely.",
        "model": "gpt-4.1",
        "allowed_tools": ["search"],
    }

    response = client_as(owner_user.id).post(
        f"/teams/{owner_team.id}/agents/", json=payload
    )

    assert response.status_code == 200
    body = response.json()
    assert body == {
        "id": body["id"],
        "name": "Assistant",
        "team_id": owner_team.id,
        "version": 1,
    }

    agent = await AgentRepository(async_db_session).get_by_id(body["id"])
    assert agent is not None
    assert agent.team_id == owner_team.id
    assert agent.current_version == 1


@pytest.mark.asyncio
async def test_initial_version_created_automatically(
    client_as, owner_user, owner_team, async_db_session
):
    """Version 1 is created with instructions, default model and no tools."""
    response = client_as(owner_user.id).post(
        f"/teams/{owner_team.id}/agents/",
        json={"name": "Assistant", "instructions": "Answer politely."},
    )
    assert response.status_code == 200
    agent_id = response.json()["id"]

    version = await AgentRepository(async_db_session).get_version(agent_id, 1)

    assert version is not None
    assert version.version == 1
    assert version.instructions == "Answer politely."
    assert version.model == "gpt-4.1"
    assert version.allowed_tools == []


@pytest.mark.asyncio
async def test_allowed_tools_are_recorded(
    client_as, owner_user, owner_team, async_db_session
):
    """Allowed tools from the request are stored on the initial version."""
    tools = ["search", "http", "calendar"]

    response = client_as(owner_user.id).post(
        f"/teams/{owner_team.id}/agents/",
        json={
            "name": "Assistant",
            "instructions": "Answer politely.",
            "allowed_tools": tools,
        },
    )
    assert response.status_code == 200

    version = await AgentRepository(async_db_session).get_version(
        response.json()["id"], 1
    )
    assert version.allowed_tools == tools


def test_instructions_are_mandatory(client_as, owner_user, owner_team):
    """Missing, empty or whitespace-only instructions are rejected."""
    client = client_as(owner_user.id)
    url = f"/teams/{owner_team.id}/agents/"

    missing = client.post(url, json={"name": "Assistant"})
    assert missing.status_code == 422

    empty = client.post(url, json={"name": "Assistant", "instructions": ""})
    assert empty.status_code == 422

    blank = client.post(url, json={"name": "Assistant", "instructions": "   "})
    assert blank.status_code == 400
    assert blank.json()["detail"] == "Instructions are required"


def test_name_validation(client_as, owner_user, owner_team):
    """Agent names must satisfy the schema constraints."""
    response = client_as(owner_user.id).post(
        f"/teams/{owner_team.id}/agents/",
        json={"name": "a", "instructions": "Answer politely."},
    )
    assert response.status_code == 422


def test_list_agents_for_team(
    client_as, owner_user, other_user, owner_team, other_team
):
    """GET /agents lists only agents from the requested team."""
    owner_client = client_as(owner_user.id)
    first = owner_client.post(
        f"/teams/{owner_team.id}/agents/",
        json={"name": "Assistant", "instructions": "Answer politely."},
    ).json()
    second = owner_client.post(
        f"/teams/{owner_team.id}/agents/",
        json={"name": "Reviewer", "instructions": "Review code."},
    ).json()

    client_as(other_user.id).post(
        f"/teams/{other_team.id}/agents/",
        json={"name": "Foreign", "instructions": "Do something else."},
    )

    response = client_as(owner_user.id).get(f"/teams/{owner_team.id}/agents/")

    assert response.status_code == 200
    assert response.json() == [
        {"id": first["id"], "name": "Assistant", "team_id": owner_team.id},
        {"id": second["id"], "name": "Reviewer", "team_id": owner_team.id},
    ]


@pytest.mark.asyncio
async def test_allowed_tools_default_is_not_shared_between_agents(
    client_as, owner_user, owner_team, async_db_session
):
    """Agents created without allowed_tools do not inherit tools from others."""
    client = client_as(owner_user.id)
    url = f"/teams/{owner_team.id}/agents/"

    plain = client.post(
        url, json={"name": "Plain", "instructions": "Answer politely."}
    ).json()
    client.post(
        url,
        json={
            "name": "Equipped",
            "instructions": "Answer politely.",
            "allowed_tools": ["search"],
        },
    )

    version = await AgentRepository(async_db_session).get_version(plain["id"], 1)
    assert version.allowed_tools == []
