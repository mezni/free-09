from fastapi.testclient import TestClient

from agent_platform.main import create_app


def test_list_knowledge_domains():
    response = TestClient(create_app()).get("/api/v1/knowledge")
    assert response.status_code == 200
    payload = response.json()
    assert {item["id"] for item in payload} == {"common", "app", "bi"}
    common = next(item for item in payload if item["id"] == "common")
    assert "app-team" in common["teams"]
    assert common["document_count"] == 0


def test_get_knowledge_domain():
    response = TestClient(create_app()).get("/api/v1/knowledge/bi")
    assert response.status_code == 200
    assert response.json()["name"] == "Business Intelligence Knowledge"


def test_unknown_knowledge_domain_returns_404():
    response = TestClient(create_app()).get("/api/v1/knowledge/not-found")
    assert response.status_code == 404
