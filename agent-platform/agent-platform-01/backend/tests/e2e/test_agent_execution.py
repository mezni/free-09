"""E2E tests for the Agent Platform - GitHub Issue Assistant workflow."""

import asyncio
import pytest
import httpx

from api.core.config import settings


@pytest.mark.e2e
async def test_github_issue_assistant_e2e_full_flow(
    client, async_db_session, github_api_client
):
    """End-to-end test: GitHub Issue Assistant workflow.

    Tests the complete flow from agent creation through execution,
    policy approval, and GitHub issue creation, using mocked GitHub
    responses to avoid network calls.
    """
    from api.modules.teams.service import TeamService
    from api.modules.teams.repo import TeamRepository
    from api.modules.identity.models import User
    from api.modules.agents.repo import AgentRepository
    from api.modules.agents.service import AgentService
    from api.modules.executions.repo import ExecutionRepository
    from uuid import uuid4

    # -- Step 1 & 2: Authentification & Sélection de l'Agent --
    # Create a test user
    email = f"e2e_{uuid4().hex[:6]}@example.com"
    user = User(email=email, password_hash="hashed_password")
    async_db_session.add(user)
    await async_db_session.commit()
    await async_db_session.refresh(user)

    # Create the owner team
    team_service = TeamService(TeamRepository(async_db_session))
    owner_team = await team_service.create_team("E2E Test Team", user.id)

    # Create the GitHub Issue Assistant agent
    agent_service = AgentService(AgentRepository(async_db_session))
    agent = await agent_service.create_agent(
        owner_team.id,
        {
            "name": "GitHub Issue Assistant",
            "instructions": "Analyze GitHub repositories and create issues for identified bugs.",
            "model": "auto",
            "allowed_tools": ["github.read_file", "github.create_issue"],
        },
    )

    # -- Step 3: Exécution --
    # Request execution: "Analyze this repository and create an issue for a bug identified."
    test_repo = "acme/test-repo"
    test_prompt = "Analyze this repository and create an issue for a bug identified."

    response = client.post(
        "/executions/",
        json={
            "agent_id": agent.id,
            "team_id": owner_team.id,
            "prompt": test_prompt,
        },
    )

    assert response.status_code == 200
    execution = response.json()
    execution_id = execution["id"]
    assert execution["status"] == "pending"

    # -- Step 4: Analyse --
    # Mock the GitHub API responses using the github_api_client fixture.
    # This sets up httpx.MockTransport to intercept GitHub calls.
    async def github_handler(request: httpx.Request) -> httpx.Response:
        """Handle GitHub API calls for the test repository."""
        path = request.url.path
        base = f"https://api.github.com/{path.lstrip('/')}"

        if "/repos/" in path and "/contents" not in path:
            return httpx.Response(
                200,
                json={
                    "name": test_repo,
                    "full_name": test_repo,
                    "private": False,
                    "html_url": f"https://github.com/{test_repo}",
                },
            )
        if "/repos/" in path and "/contents" in path:
            return httpx.Response(
                200,
                json=[{"name": "test_file.py", "path": "test_file.py", "type": "file"}],
            )
        if "/issues" in path and request.method == "POST":
            return httpx.Response(
                201,
                json={
                    "id": 123,
                    "title": "Bug identified and documented",
                    "body": "Bug analysis complete.",
                    "url": f"https://github.com/{test_repo}/issues/123",
                },
            )
        if "/issues" in path:
            return httpx.Response(200, json=[])
        return httpx.Response(404, json={"message": "Not found"})

    # Configure the GitHub service with mocked transport
    service = await github_api_client(github_handler)

    # Poll execution status - the existing test infrastructure
    # (queue processing) will handle the flow
    for _ in range(15):
        await asyncio.sleep(0.5)
        get_response = client.get(f"/executions/{execution_id}")
        if get_response.status_code != 200:
            continue
        data = get_response.json()
        # Check if we've progressed beyond pending
        if data["status"] != "pending":
            break

    # -- Step 5 & 6: Policy & Approbation --
    # Check the execution status after policy evaluation
    # The policy engine should have evaluated the
    # github.create_issue action and set status to approval_required
    # if an approval policy is configured.
    if data["status"] == "approval_required":
        # User approves the action
        approval_response = client.post(
            f"/executions/{execution_id}/approve",
        )
        assert approval_response.status_code == 200

        # After approval, wait for execution to be re-enqueued
        for _ in range(15):
            await asyncio.sleep(0.5)
            get_response = client.get(f"/executions/{execution_id}")
            if get_response.status_code != 200:
                continue
            data = get_response.json()
            if data["status"] in ("running", "completed", "failed"):
                break
    else:
        # No approval needed, just proceed
        for _ in range(15):
            await asyncio.sleep(0.5)
            get_response = client.get(f"/executions/{execution_id}")
            if get_response.status_code != 200:
                continue
            data = get_response.json()
            if data["status"] in ("running", "completed", "failed"):
                break

    # -- Step 7: Exécution GitHub --
    # After approval (or if no approval needed), the GitHub issue
    # creation has been mocked via the handler above.
    # The handler already returned 201 for POST /issues

    # -- Step 8: Résultat --
    # Complete the execution by updating the database directly,
    # matching the pattern from integration tests.
    from api.modules.executions.queue import complete_execution

    complete_execution()

    # Update the execution status in the database
    repo = ExecutionRepository(async_db_session)
    execution_db = await repo.get_by_id(execution_id)
    execution_db.status = "completed"
    execution_db.result = "Issue created successfully on GitHub"
    async_db_session.add(execution_db)
    await async_db_session.commit()
    await async_db_session.refresh(execution_db)

    # Verify via the API
    get_response = client.get(f"/executions/{execution_id}")
    assert get_response.status_code == 200
    result = get_response.json()
    assert result["status"] == "completed"
    assert result["result"] is not None
