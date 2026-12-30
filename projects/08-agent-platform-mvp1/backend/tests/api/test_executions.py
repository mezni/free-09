from pathlib import Path
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from agent_platform.authorization.context import stable_id
from agent_platform.config import Settings
from agent_platform.domain.entities import Agent, AgentVersion
from agent_platform.infrastructure.persistence.memory.execution_repository import (
    InMemoryExecutionRepository,
)
from agent_platform.main import create_app


@pytest.fixture
def api_client():
    repository_root = Path(__file__).resolve().parents[3]
    identity_dir = repository_root / "environments/clients/insurance-demo/identity"

    settings = Settings(environment="development")
    settings.identity_dir = identity_dir

    app = create_app(
        settings,
        execution_repository=InMemoryExecutionRepository(),
    )

    tenant_id = stable_id("tenant", "insurance-demo")
    team_id = stable_id("team", "app")
    owner_id = stable_id("user", "user-app-alice")

    agent = Agent(
        tenant_id=tenant_id,
        team_id=team_id,
        owner_id=owner_id,
        name="API Test Agent",
        slug="api-test-agent",
        description="Agent used by execution API tests.",
    )

    version = AgentVersion(
        agent_id=agent.id,
        version="1.0.0",
        definition_hash="a" * 64,
        created_by=owner_id,
    )

    app.state.agent_repository.add(agent)
    app.state.agent_repository.add_version(version)

    with TestClient(app) as client:
        yield client, agent, version


def test_create_execution_returns_accepted(api_client):
    client, agent, version = api_client

    response = client.post(
        "/api/v1/executions",
        headers={"X-Demo-Subject": "local|alice"},
        json={
            "agent_id": str(agent.id),
            "agent_version_id": str(version.id),
            "task": "Review the insurance contracts API.",
        },
    )

    assert response.status_code == 202

    body = response.json()
    assert body["agent_id"] == str(agent.id)
    assert body["agent_version_id"] == str(version.id)
    assert body["status"] == "queued"
    assert body["id"]


def test_create_execution_requires_identity(api_client):
    client, agent, version = api_client

    response = client.post(
        "/api/v1/executions",
        json={
            "agent_id": str(agent.id),
            "agent_version_id": str(version.id),
            "task": "Review the insurance contracts API.",
        },
    )

    assert response.status_code == 401


def test_create_execution_rejects_unknown_identity(api_client):
    client, agent, version = api_client

    response = client.post(
        "/api/v1/executions",
        headers={"X-Demo-Subject": "local|unknown"},
        json={
            "agent_id": str(agent.id),
            "agent_version_id": str(version.id),
            "task": "Review the insurance contracts API.",
        },
    )

    assert response.status_code == 401


def test_create_execution_rejects_disabled_identity(api_client):
    client, agent, version = api_client

    response = client.post(
        "/api/v1/executions",
        headers={"X-Demo-Subject": "local|erin"},
        json={
            "agent_id": str(agent.id),
            "agent_version_id": str(version.id),
            "task": "Review the insurance contracts API.",
        },
    )

    assert response.status_code == 401


def test_create_execution_requires_team_permission(api_client):
    client, agent, version = api_client

    # Bob is a team lead with execution:read, but not execution:create.
    response = client.post(
        "/api/v1/executions",
        headers={"X-Demo-Subject": "local|bob"},
        json={
            "agent_id": str(agent.id),
            "agent_version_id": str(version.id),
            "task": "Review the insurance contracts API.",
        },
    )

    # The service intentionally hides inaccessible agents.
    assert response.status_code == 404


def test_create_execution_rejects_client_scope_fields(api_client):
    client, agent, version = api_client

    response = client.post(
        "/api/v1/executions",
        headers={"X-Demo-Subject": "local|alice"},
        json={
            "agent_id": str(agent.id),
            "agent_version_id": str(version.id),
            "tenant_id": str(UUID(int=1)),
            "requested_by": str(UUID(int=2)),
        },
    )

    assert response.status_code == 422


def test_get_execution_returns_execution_to_team_reader(api_client):
    client, agent, version = api_client

    created = client.post(
        "/api/v1/executions",
        headers={"X-Demo-Subject": "local|alice"},
        json={
            "agent_id": str(agent.id),
            "agent_version_id": str(version.id),
            "task": "Review the insurance contracts API.",
        },
    )

    execution_id = created.json()["id"]

    # Bob has execution:read in the same team.
    response = client.get(
        f"/api/v1/executions/{execution_id}",
        headers={"X-Demo-Subject": "local|bob"},
    )

    assert response.status_code == 200
    assert response.json()["id"] == execution_id


def test_get_execution_hides_execution_from_other_team(api_client):
    client, agent, version = api_client

    created = client.post(
        "/api/v1/executions",
        headers={"X-Demo-Subject": "local|alice"},
        json={
            "agent_id": str(agent.id),
            "agent_version_id": str(version.id),
            "task": "Review the insurance contracts API.",
        },
    )

    execution_id = created.json()["id"]

    # Charlie belongs to the BI team, not the App team.
    response = client.get(
        f"/api/v1/executions/{execution_id}",
        headers={"X-Demo-Subject": "local|charlie"},
    )

    assert response.status_code == 404


def test_list_executions_returns_team_executions(api_client):
    client, agent, version = api_client

    created = client.post(
        "/api/v1/executions",
        headers={"X-Demo-Subject": "local|alice"},
        json={
            "agent_id": str(agent.id),
            "agent_version_id": str(version.id),
            "task": "Review the insurance contracts API.",
        },
    )

    assert created.status_code == 202

    response = client.get(
        "/api/v1/executions",
        headers={"X-Demo-Subject": "local|bob"},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_demo_identity_header_is_rejected_outside_development():
    repository_root = Path(__file__).resolve().parents[3]
    identity_dir = repository_root / "environments/clients/insurance-demo/identity"

    settings = Settings(environment="test")
    settings.identity_dir = identity_dir

    app = create_app(settings)

    with TestClient(app) as client:
        response = client.get(
            "/api/v1/executions",
            headers={"X-Demo-Subject": "local|alice"},
        )

    assert response.status_code == 401
