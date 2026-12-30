from pathlib import Path

import yaml

ROOT_DIR = Path(__file__).resolve().parents[2]
CLIENT_DIR = ROOT_DIR / "environments" / "clients" / "insurance-demo"
POLICY_DIR = CLIENT_DIR / "policies"
SECURITY_DIR = CLIENT_DIR / "databases" / "bi" / "security"


def load_yaml(path: Path) -> dict:
    assert path.is_file(), f"Missing configuration: {path}"
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def test_data_classification_configuration():
    config = load_yaml(POLICY_DIR / "data-classification.yaml")

    assert config["tenant"]["id"] == "insurance-demo"

    classifications = {item["id"] for item in config["classifications"]}

    assert classifications == {
        "public",
        "internal",
        "confidential",
        "restricted",
    }

    resources = {item["id"]: item for item in config["resources"]}

    assert resources["bi.customer"]["classification"] == "confidential"
    assert resources["bi.customer"]["contains_personal_data"] is True

    assert resources["bi.insurance_product"]["classification"] == "internal"


def test_access_control_defaults_to_deny():
    config = load_yaml(POLICY_DIR / "access-control.yaml")

    assert config["tenant_id"] == "insurance-demo"
    assert config["authorization"]["default_effect"] == "deny"
    assert config["authorization"]["enforce_server_side"] is True


def test_app_and_bi_team_resources_are_separated():
    config = load_yaml(POLICY_DIR / "access-control.yaml")

    app_resources = {item["id"] for item in config["teams"]["app"]["resources"]}

    bi_resources = {item["id"] for item in config["teams"]["bi"]["resources"]}

    assert "repository.insurance-contracts" in app_resources
    assert "repository.insurance-bi" in bi_resources

    assert "database.bi" not in app_resources
    assert "database.bi" in bi_resources


def test_bi_database_role_is_read_only():
    config = load_yaml(POLICY_DIR / "access-control.yaml")

    roles = config["database"]["roles"]

    bi_role = next(role for role in roles if role["id"] == "insurance_bi_reader")

    permissions = bi_role["permissions"]

    assert bi_role["team_id"] == "bi"
    assert permissions["connect"] is True
    assert permissions["insert"] is False
    assert permissions["update"] is False
    assert permissions["delete"] is False
    assert permissions["truncate"] is False
    assert permissions["create"] is False
    assert permissions["alter"] is False
    assert permissions["select_tables"] == []

    assert set(permissions["select_views"]) == {
        "bi.v_contract_portfolio",
        "bi.v_monthly_premium",
        "bi.v_claims_by_product",
        "bi.v_business_kpis",
    }


def test_security_baseline_is_restrictive():
    config = load_yaml(POLICY_DIR / "security-baseline.yaml")

    assert config["tenant"]["id"] == "insurance-demo"
    assert config["authorization"]["default_effect"] == "deny"
    assert config["database"]["agent_access"] == "read_only"
    assert config["database"]["approved_views_only"] is True
    assert config["execution"]["production_access"] is False
    assert config["secrets"]["commit_secrets"] is False


def test_postgresql_security_sql_files_exist():
    for filename in (
        "roles.sql",
        "set-reader-password.sql",
        "verify-permissions.sql",
    ):
        path = SECURITY_DIR / filename
        assert path.is_file(), f"Missing SQL security file: {filename}"
        assert path.stat().st_size > 0


def test_postgresql_role_sql_has_restrictive_attributes():
    sql = (SECURITY_DIR / "roles.sql").read_text(encoding="utf-8").upper()

    for required in (
        "NOSUPERUSER",
        "NOCREATEDB",
        "NOCREATEROLE",
        "NOREPLICATION",
        "NOBYPASSRLS",
        "GRANT USAGE ON SCHEMA BI",
        "INSURANCE_BI_READER",
    ):
        assert required in sql


def test_no_plaintext_database_password_in_security_files():
    files = [
        SECURITY_DIR / "roles.sql",
        SECURITY_DIR / "set-reader-password.sql",
        SECURITY_DIR / "verify-permissions.sql",
    ]

    for path in files:
        content = path.read_text(encoding="utf-8").lower()
        assert "bi_db_password=" not in content
        assert "password = 'insurance" not in content
