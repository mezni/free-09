from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from agent_platform.api.app import create_app


PROJECT_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def client() -> TestClient:
    app = create_app(
        project_root=PROJECT_ROOT,
        demo_mode=True,
    )

    return TestClient(app)


def test_health_endpoint(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_list_agents(client: TestClient) -> None:
    response = client.get("/api/v1/agents")

    assert response.status_code == 200

    agents = response.json()

    assert len(agents) >= 1
    assert any(agent["name"] == "code-review-agent" for agent in agents)


def test_get_agent(client: TestClient) -> None:
    response = client.get("/api/v1/agents/code-review-agent")

    assert response.status_code == 200

    agent = response.json()

    assert agent["name"] == "code-review-agent"
    assert agent["version"] == "1.0.0"
    assert agent["status"] == "published"
    assert agent["runtime"]["type"] == "python"


def test_get_unknown_agent_returns_404(
    client: TestClient,
) -> None:
    response = client.get("/api/v1/agents/unknown-agent")

    assert response.status_code == 404


def test_execute_agent(client: TestClient) -> None:
    response = client.post(
        "/api/v1/agents/code-review-agent/executions",
        json={
            "requested_by": "api-test-user",
            "input": {
                "code": ('API_KEY = "test-secret"\n# TODO: fix this'),
                "file_path": "example.py",
                "standards": [
                    {
                        "id": "SEC-001",
                        "enabled": True,
                        "severity": "high",
                    },
                    {
                        "id": "QUAL-001",
                        "enabled": True,
                        "severity": "medium",
                    },
                ],
            },
        },
    )

    assert response.status_code == 201

    execution = response.json()

    assert execution["agent_name"] == "code-review-agent"
    assert execution["requested_by"] == "api-test-user"
    assert execution["status"] == "succeeded"
    assert execution["result"] is not None
    assert len(execution["result"]["findings"]) == 2

    assert "id" in execution


def test_get_execution(client: TestClient) -> None:
    execute_response = client.post(
        "/api/v1/agents/code-review-agent/executions",
        json={
            "requested_by": "api-test-user",
            "input": {
                "code": "def calculate():\n    return 10",
                "file_path": "clean.py",
            },
        },
    )

    assert execute_response.status_code == 201

    execution_id = execute_response.json()["id"]

    response = client.get(f"/api/v1/executions/{execution_id}")

    assert response.status_code == 200
    assert response.json()["id"] == execution_id


def test_get_unknown_execution_returns_404(
    client: TestClient,
) -> None:
    response = client.get("/api/v1/executions/00000000-0000-0000-0000-000000000001")

    assert response.status_code == 404


def test_invalid_execution_request_returns_422(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/agents/code-review-agent/executions",
        json={
            "requested_by": "api-test-user",
            "input": "not-an-object",
        },
    )

    assert response.status_code == 422
