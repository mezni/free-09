from pathlib import Path

import yaml

ROOT_DIR = Path(__file__).resolve().parents[2]
CLIENT_DIR = ROOT_DIR / "environments" / "clients" / "insurance-demo"
CONFIG_PATH = CLIENT_DIR / "integrations.yaml"


def load_config() -> dict:
    assert CONFIG_PATH.is_file(), "integrations.yaml is missing"
    return yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))


def test_tenant_configuration():
    config = load_config()

    assert config["tenant"]["id"] == "insurance-demo"
    assert config["version"] == "1.0"


def test_required_integrations_are_registered():
    config = load_config()

    integration_ids = {integration["id"] for integration in config["integrations"]}

    assert integration_ids == {
        "github-insurance-contracts",
        "github-insurance-bi",
        "insurance-postgresql",
        "insurance-documentation",
        "insurance-bi-documentation",
    }


def test_integration_ids_are_unique():
    config = load_config()

    ids = [integration["id"] for integration in config["integrations"]]

    assert len(ids) == len(set(ids))


def test_git_integrations_have_valid_paths():
    config = load_config()

    for integration in config["integrations"]:
        if integration["type"] != "git":
            continue

        repository = integration["repository"]

        source_path = CLIENT_DIR / repository["path"]
        remote_path = CLIENT_DIR / repository["remote_path"]

        assert source_path.is_dir()
        assert not (source_path / ".git").exists()
        assert remote_path.is_dir() or not remote_path.exists()

        assert repository["default_branch"] == "main"
        assert integration["permissions"]["write"] is False


def test_database_integration_is_read_only():
    config = load_config()

    database = next(item for item in config["integrations"] if item["id"] == "insurance-postgresql")

    assert database["type"] == "database"
    assert database["provider"] == "postgresql"
    assert database["connection"]["schema"] == "bi"
    assert database["permissions"]["read"] is True
    assert database["permissions"]["write"] is False
    assert database["allowed_resources"]


def test_documentation_sources_exist():
    config = load_config()

    documentation = next(
        item for item in config["integrations"] if item["id"] == "insurance-documentation"
    )

    source_dir = CLIENT_DIR / documentation["source"]["path"]

    assert source_dir.is_dir()

    for resource in documentation["allowed_resources"]:
        assert (source_dir / resource).is_file()


def test_all_integrations_have_allowlists():
    config = load_config()

    for integration in config["integrations"]:
        assert integration["status"] == "enabled"
        assert integration["team_id"] in {"app", "bi"}
        assert integration["allowed_resources"]


def test_bi_repository_documentation_exists():
    repository = CLIENT_DIR / "repositories" / "insurance-bi"

    required_documents = [
        "README.md",
        "data-dictionary.md",
        "data-model.md",
        "business-metrics.md",
    ]

    for document in required_documents:
        path = repository / document
        assert path.is_file(), f"Missing BI document: {document}"
        assert path.stat().st_size > 0, f"Empty BI document: {document}"
