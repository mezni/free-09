from pathlib import Path

from fastapi.testclient import TestClient

from agent_platform.main import create_app
from agent_platform.modules.agents.repository import AgentRegistryRepository

ROOT = Path(__file__).resolve().parents[3]


def test_agent_registry_list_and_detail():
    client = TestClient(create_app())
    response = client.get("/api/v1/agents")
    assert response.status_code == 200
    agents = response.json()
    assert {agent["id"] for agent in agents} == {"dev-agent", "review-agent", "bi-agent"}
    detail = client.get("/api/v1/agents/review-agent")
    assert detail.status_code == 200
    assert detail.json()["capabilities"] == ["code_review", "security_analysis", "quality_analysis"]


def test_unknown_agent_returns_404():
    assert TestClient(create_app()).get("/api/v1/agents/missing").status_code == 404


def test_team_agents_are_resolved_from_team_config():
    response = TestClient(create_app()).get("/api/v1/teams/app-team/agents")
    assert response.status_code == 200
    assert {agent["id"] for agent in response.json()} == {"dev-agent", "review-agent"}


def test_manifest_id_must_match_directory(tmp_path):
    agent_dir = tmp_path / "folder-name"
    agent_dir.mkdir()
    (agent_dir / "agent.json").write_text(
        '{"id":"different-id","name":"Test","description":"Test agent",'
        '"version":"1.0.0","status":"draft","runtime":"python",'
        '"entrypoint":"sample:Agent","owner":"app-team"}',
        encoding="utf-8",
    )
    repo = AgentRegistryRepository(tmp_path, ROOT / "config" / "teams.json")
    try:
        repo.list()
        assert False, "Expected invalid directory/id mapping to fail"
    except RuntimeError as exc:
        assert "must match directory" in str(exc)
