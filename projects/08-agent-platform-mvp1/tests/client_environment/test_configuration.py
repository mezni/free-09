from pathlib import Path

import yaml

ROOT_DIR = Path(__file__).resolve().parents[2]
CLIENT_DIR = ROOT_DIR / "environments" / "clients" / "insurance-demo"


def load_yaml(path: Path) -> dict:
    with path.open(encoding="utf-8") as file:
        document = yaml.safe_load(file)

    assert isinstance(document, dict), f"Expected YAML mapping in {path}"
    return document


def test_client_configuration_has_expected_identity() -> None:
    config = load_yaml(CLIENT_DIR / "client.yaml")

    assert config["kind"] == "ClientEnvironment"
    assert config["metadata"]["name"] == "insurance-demo"
    assert config["spec"]["tenant"]["id"] == "insurance-demo"


def test_client_environment_is_synthetic_and_non_production() -> None:
    config = load_yaml(CLIENT_DIR / "client.yaml")

    assert config["spec"]["environment"]["dataClassification"] == "synthetic"
    assert config["spec"]["environment"]["productionAccess"] is False


def test_expected_teams_are_declared() -> None:
    config = load_yaml(CLIENT_DIR / "client.yaml")

    assert set(config["spec"]["teams"]) == {"app", "bi"}


def test_team_configurations_belong_to_the_client_tenant() -> None:
    for team_id in ("app", "bi"):
        team = load_yaml(CLIENT_DIR / "teams" / f"{team_id}.yaml")

        assert team["kind"] == "Team"
        assert team["metadata"]["id"] == team_id
        assert team["spec"]["tenantId"] == "insurance-demo"


def test_team_repositories_are_distinct() -> None:
    app_team = load_yaml(CLIENT_DIR / "teams" / "app.yaml")
    bi_team = load_yaml(CLIENT_DIR / "teams" / "bi.yaml")

    app_repositories = set(app_team["spec"]["repositories"])
    bi_repositories = set(bi_team["spec"]["repositories"])

    assert app_repositories == {"insurance-contracts"}
    assert bi_repositories == {"insurance-bi"}
    assert app_repositories.isdisjoint(bi_repositories)
