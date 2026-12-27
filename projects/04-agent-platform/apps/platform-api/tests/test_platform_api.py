from pathlib import Path

import pytest
from agent_platform.bootstrap import create_application
from fastapi.testclient import TestClient


@pytest.fixture
def client(tmp_path: Path) -> TestClient:
    root = Path(__file__).resolve().parents[3]
    app = create_application(project_root=root, database_path=tmp_path / "test.db")
    return TestClient(app)


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_list_agents(client: TestClient) -> None:
    response = client.get("/agents")
    assert response.status_code == 200
    assert response.json()[0]["name"] == "code-review-agent"


def test_bad_sample_returns_two_findings(client: TestClient) -> None:
    root = Path(__file__).resolve().parents[3]
    code = (root / "examples/code-review/sample_bad.py").read_text(encoding="utf-8")
    response = client.post("/executions", json={"code": code})
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "succeeded"
    assert {finding["rule"] for finding in payload["findings"]} == {
        "SEC-001",
        "QUAL-001",
    }

    execution = client.get(f"/executions/{payload['executionId']}")
    assert execution.status_code == 200
    assert execution.json()["status"] == "succeeded"


def test_fixed_sample_has_no_findings(client: TestClient) -> None:
    root = Path(__file__).resolve().parents[3]
    code = (root / "examples/code-review/sample_fixed.py").read_text(encoding="utf-8")
    response = client.post("/executions", json={"code": code})
    assert response.status_code == 200
    assert response.json()["findings"] == []


def test_wrong_user_is_forbidden(client: TestClient) -> None:
    response = client.post(
        "/executions",
        json={"code": "print('hello')", "user": "another-user"},
    )
    assert response.status_code == 403


def test_unknown_agent_is_rejected(client: TestClient) -> None:
    response = client.post(
        "/executions",
        json={"agent": "missing-agent", "code": "print('hello')"},
    )
    assert response.status_code == 400


def test_empty_code_is_rejected(client: TestClient) -> None:
    response = client.post("/executions", json={"code": ""})
    assert response.status_code == 422


def test_missing_execution_is_not_found(client: TestClient) -> None:
    response = client.get("/executions/not-a-real-id")
    assert response.status_code == 404
