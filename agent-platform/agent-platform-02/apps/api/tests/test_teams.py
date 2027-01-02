from pathlib import Path

from fastapi.testclient import TestClient

from agent_platform.main import create_app
from agent_platform.modules.teams.repository import TeamsConfigRepository
from agent_platform.modules.teams.service import TeamsService

ROOT = Path(__file__).resolve().parents[3]


def test_teams_list_and_detail():
    app = create_app()
    app.state.teams_service = TeamsService(TeamsConfigRepository(ROOT / "config" / "teams.json"))
    client = TestClient(app)
    response = client.get("/api/v1/teams")
    assert response.status_code == 200
    assert len(response.json()) == 3
    detail = client.get("/api/v1/teams/app-team")
    assert detail.status_code == 200
    assert detail.json()["members_count"] == 2
    assert detail.json()["agents"] == ["dev-agent", "review-agent"]


def test_unknown_team_returns_404():
    app = create_app()
    app.state.teams_service = TeamsService(TeamsConfigRepository(ROOT / "config" / "teams.json"))
    assert TestClient(app).get("/api/v1/teams/missing").status_code == 404
