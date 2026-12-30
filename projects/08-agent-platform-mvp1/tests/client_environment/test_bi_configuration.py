from pathlib import Path

import yaml

ROOT_DIR = Path(__file__).resolve().parents[2]

BI_DIR = ROOT_DIR / "environments" / "clients" / "insurance-demo" / "databases" / "bi"

BI_REPOSITORY_DIR = (
    ROOT_DIR / "environments" / "clients" / "insurance-demo" / "repositories" / "insurance-bi"
)


def test_bi_sql_files_exist() -> None:
    for filename in (
        "schema.sql",
        "seed.sql",
        "views.sql",
        "verify.sql",
    ):
        assert (BI_DIR / filename).is_file()


def test_bi_repository_documentation_exists() -> None:
    for filename in (
        "README.md",
        "data-dictionary.md",
        "business-metrics.md",
        "data-model.md",
    ):
        assert (BI_REPOSITORY_DIR / filename).is_file()


def test_client_registers_bi_systems() -> None:
    config_file = ROOT_DIR / "environments" / "clients" / "insurance-demo" / "client.yaml"

    config = yaml.safe_load(config_file.read_text(encoding="utf-8"))

    systems = {system["id"]: system for system in config["spec"]["systems"]}

    assert "insurance-bi-database" in systems
    assert "insurance-bi" in systems

    assert systems["insurance-bi-database"]["schema"] == "bi"
    assert systems["insurance-bi"]["repository"] == "insurance-bi"


def test_seed_data_contains_expected_entities() -> None:
    seed_sql = (BI_DIR / "seed.sql").read_text(encoding="utf-8")

    for table in (
        "bi.customer",
        "bi.insurance_product",
        "bi.insurance_contract",
        "bi.claim",
        "bi.payment",
    ):
        assert f"INSERT INTO {table}" in seed_sql


def test_analytical_views_are_declared() -> None:
    views_sql = (BI_DIR / "views.sql").read_text(encoding="utf-8")

    for view in (
        "v_contract_portfolio",
        "v_monthly_premium",
        "v_claims_by_product",
        "v_business_kpis",
    ):
        assert f"VIEW bi.{view}" in views_sql
