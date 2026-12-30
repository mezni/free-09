
# Insurance Demo — Environment Validation

**Version:** 0.7.0  
**Status:** Draft  
**Scope:** MVP0 — Client SI Simulation

## Purpose

Validate the reproducibility and technical integrity of the
simulated insurance client environment.

## Prerequisites

- Docker Engine and Docker Compose
- Python environment managed by uv
- Git
- Local `.env` configured
- Synthetic data only

## Start the environment

From the repository root:

```bash
./scripts/client-env/up.sh
```

## Initialize BI data

```bash
./scripts/client-env/init-bi.sh
```

## Apply security configuration

```bash
./scripts/client-env/apply-security.sh
```

## Run validation

```bash
./scripts/client-env/validate-demo.sh
```

## Run automated tests

```bash
uv run pytest tests/client_environment -v

cd environments/clients/insurance-demo/repositories/insurance-contracts
uv run pytest -v
cd -
```

## Stop the environment

```bash
./scripts/client-env/down.sh
```

## Validation criteria

- Client configuration is valid.
- App and BI teams are defined.
- Simulated identities and memberships exist.
- Application tests pass.
- PostgreSQL and BI views are available.
- Git repositories contain a main branch.
- Documentation sources are populated.
- BI reader can access approved views.
- BI reader cannot access base tables directly.
- Production access remains disabled.
- Local secrets are excluded from Git.

## Limitations

This environment uses synthetic data and local integrations.
It is not a production deployment and does not establish
production-grade identity, Git authorization, or compliance.

The full VS Code, MCP, agent execution and traceability
workflow is validated in subsequent MVP increments.

