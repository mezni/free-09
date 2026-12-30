from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CLIENT = ROOT / "environments/clients/insurance-demo"


def read_yaml(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def test_client_environment_identity():
    config = read_yaml(CLIENT / "client.yaml")

    assert config["kind"] == "ClientEnvironment"
    assert config["metadata"]["name"] == "insurance-demo"
    assert config["spec"]["tenant"]["id"] == "insurance-demo"
    assert set(config["spec"]["teams"]) == {"app", "bi"}


def test_production_access_is_disabled():
    config = read_yaml(CLIENT / "client.yaml")

    assert config["spec"]["environment"]["productionAccess"] is False
    assert config["spec"]["environment"]["dataClassification"] == "synthetic"


def test_identity_configuration_exists():
    for filename in ("users.yaml", "roles.yaml", "memberships.yaml"):
        path = CLIENT / "identity" / filename
        assert path.is_file()
        assert path.stat().st_size > 0


def test_team_configuration_exists():
    for filename in ("app.yaml", "bi.yaml"):
        path = CLIENT / "teams" / filename
        assert path.is_file()
        assert path.stat().st_size > 0


def test_required_bi_sql_files_exist():
    database = CLIENT / "databases/bi"

    for filename in ("schema.sql", "seed.sql", "views.sql", "verify.sql"):
        path = database / filename
        assert path.is_file()
        assert path.stat().st_size > 0


def test_security_policies_exist():
    policies = CLIENT / "policies"

    for filename in (
        "access-control.yaml",
        "data-classification.yaml",
        "security-baseline.yaml",
    ):
        path = policies / filename
        assert path.is_file()
        assert path.stat().st_size > 0


def test_bi_documentation_is_complete():
    repository = CLIENT / "repositories/insurance-bi"

    for filename in (
        "README.md",
        "data-dictionary.md",
        "data-model.md",
        "business-metrics.md",
    ):
        path = repository / filename
        assert path.is_file()
        assert path.stat().st_size > 0


def test_application_repository_exists():
    repository = CLIENT / "repositories/insurance-contracts"

    assert (repository / "pyproject.toml").is_file()
    assert (repository / "tests").is_dir()


def test_docker_compose_configuration_exists():
    compose = ROOT / "infrastructure/docker/docker-compose.client.yml"

    assert compose.is_file()
    assert compose.stat().st_size > 0
