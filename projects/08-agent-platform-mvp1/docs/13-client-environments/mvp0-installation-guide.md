# MVP 0 — Client SI Simulation
## Installation and Setup Guide

**Project:** agent-platform  
**Environment:** insurance-demo  
**Version:** 1.0.0  
**Status:** Validated  
**Platform:** Linux

---

## 1. Purpose

This guide explains how to install, configure, start, validate, stop, and reset the MVP 0 client simulation environment.

MVP 0 provides a simulated insurance-company information system used by the Agent Platform during development and demonstrations.

It includes:

- Simulated insurance client and tenant.
- Application and BI teams.
- Simulated identity and access configuration.
- Insurance Contracts application.
- PostgreSQL BI database.
- Synthetic insurance data.
- Local Git repositories.
- Business documentation and development standards.
- Integration and security configurations.

**Important:** MVP 0 is a client environment simulation. It does not contain the Agent Platform execution engine or agent orchestration logic.

---

## 2. Environment Architecture

The simulated client environment contains the following components:

| Component | Description |
|---|---|
| Tenant | `insurance-demo` |
| Application team | `app` |
| BI team | `bi` |
| Application | Insurance Contracts API |
| Database | PostgreSQL |
| Database | `insurance` |
| Database schema | `bi` |
| Git repositories | `insurance-contracts`, `insurance-bi` |
| Identity | Local simulation |
| Data | Synthetic insurance data |
| Production access | Disabled |

### Directory structure

```text
agent-platform/
├── environments/
│   └── clients/
│       └── insurance-demo/
│           ├── client.yaml
│           ├── identity/
│           ├── teams/
│           ├── systems/
│           ├── repositories/
│           │   ├── insurance-contracts/
│           │   └── insurance-bi/
│           ├── databases/
│           │   └── bi/
│           ├── documentation/
│           ├── policies/
│           ├── integrations.yaml
│           └── git/
├── infrastructure/
│   └── docker/
│       └── docker-compose.client.yml
├── scripts/
│   └── client-env/
└── tests/
    └── client_environment/
```

---

## 3. Prerequisites

Install the following tools on your Linux machine.

### 3.1 Git

```bash
sudo apt update
sudo apt install -y git
git --version
```

### 3.2 Docker Engine and Docker Compose

Install Docker Engine and the Docker Compose plugin using the official Docker installation instructions:

https://docs.docker.com/engine/install/

Verify:

```bash
docker --version
docker compose version
```

Verify Docker access:

```bash
docker info
```

If your user does not have permission to execute Docker commands, configure Docker access according to your organization's security policy.

### 3.3 Python environment manager — uv

Install `uv` using its official installation instructions:

https://docs.astral.sh/uv/getting-started/installation/

Verify:

```bash
uv --version
```

### 3.4 OpenSSL

```bash
sudo apt install -y openssl
openssl version
```

---

## 4. Get the Project

If the repository is already available locally, navigate to its root directory.

Otherwise, clone the repository:

```bash
git clone <AGENT_PLATFORM_REPOSITORY_URL>
cd agent-platform
```

Verify that you are at the project root:

```bash
git rev-parse --show-toplevel
```

Check that the MVP 0 files exist:

```bash
test -f infrastructure/docker/docker-compose.client.yml
test -f environments/clients/insurance-demo/client.yaml
test -f scripts/client-env/validate.sh
```

---

## 5. Configure Environment Variables

Create the local environment file from the supplied example:

```bash
cp .env.example .env
```

If `.env` already exists, do not overwrite it.

Generate a password for the BI read-only database account:

```bash
openssl rand -hex 32
```

Add the generated value to `.env`:

```dotenv
BI_DB_PASSWORD=<GENERATED_PASSWORD>
```

Ensure the PostgreSQL variables required by the Compose configuration are defined in `.env`.

At minimum, the BI validation scripts require:

```dotenv
POSTGRES_USER=<POSTGRES_USER>
POSTGRES_DB=<POSTGRES_DATABASE>
BI_DB_PASSWORD=<GENERATED_PASSWORD>
```

Use the values and defaults defined by the repository's `.env.example` and Docker Compose configuration. Do not introduce conflicting database credentials.

Protect the environment file:

```bash
chmod 600 .env
```

Verify that Git ignores it:

```bash
git check-ignore .env
```

**Security requirements:**

- Never commit `.env`.
- Never commit database passwords or generated secrets.
- Do not expose the BI database password to simulated agents.
- Use synthetic data only.

---

## 6. Install Python Dependencies

From the repository root:

```bash
uv sync
```

The Insurance Contracts application has its own Python project.

Install its dependencies:

```bash
uv sync --project \
  environments/clients/insurance-demo/repositories/insurance-contracts
```

Verify the Python environment:

```bash
uv run pytest tests/client_environment -q
```

---

## 7. Start the Environment

Start the client simulation infrastructure:

```bash
./scripts/client-env/up.sh
```

Check Docker Compose services:

```bash
docker compose \
  --env-file .env \
  -f infrastructure/docker/docker-compose.client.yml \
  ps
```

Check PostgreSQL readiness:

```bash
docker exec insurance-demo-postgres \
  pg_isready
```

The PostgreSQL container should be running and accepting connections.

---

## 8. Initialize the BI Database

Initialize the BI schema and synthetic data:

```bash
./scripts/client-env/init-bi.sh
```

The initialization creates the BI tables and views and inserts synthetic insurance data.

Expected tables include:

- `bi.customer`
- `bi.insurance_product`
- `bi.insurance_contract`
- `bi.claim`
- `bi.payment`

Expected views include:

- `bi.v_contract_portfolio`
- `bi.v_monthly_premium`
- `bi.v_claims_by_product`
- `bi.v_business_kpis`

Validate the database:

```bash
./scripts/client-env/validate-bi.sh
```

---

## 9. Initialize Local Git Integrations

Initialize the simulated Git repositories:

```bash
./scripts/client-env/init-integrations.sh
```

The environment provides two local bare repositories:

```text
environments/clients/insurance-demo/git/
├── insurance-contracts.git
└── insurance-bi.git
```

Validate integrations:

```bash
./scripts/client-env/validate-integrations.sh
```

The validation checks repository availability, documentation sources, PostgreSQL connectivity, BI views, and integration configuration.

---

## 10. Apply Security Configuration

Apply the simulated client security configuration:

```bash
./scripts/client-env/apply-security.sh
```

This configures the BI read-only database account.

The BI reader must have:

- Database access as configured by the security scripts.
- Usage permission on schema `bi`.
- SELECT permission on approved BI views only.
- No direct access to underlying BI tables.
- No INSERT, UPDATE, DELETE, or DDL permissions.

Validate security:

```bash
./scripts/client-env/validate-security.sh
```

---

## 11. Run the Insurance Contracts Application

The application source is located at:

```text
environments/clients/insurance-demo/repositories/insurance-contracts/
```

Start the API:

```bash
uv run --project \
  environments/clients/insurance-demo/repositories/insurance-contracts \
  uvicorn insurance_contracts.main:app \
  --reload
```

The exact import path should match the application's current entry point if it has been changed.

Check the API documentation:

```text
http://127.0.0.1:8000/docs
```

Check health:

```bash
curl http://127.0.0.1:8000/health
```

Available API operations:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/api/v1/contracts` | List contracts |
| GET | `/api/v1/contracts/{id}` | Retrieve a contract |
| POST | `/api/v1/contracts/{id}/renew` | Renew a contract |

Run application tests:

```bash
uv run --project \
  environments/clients/insurance-demo/repositories/insurance-contracts \
  pytest
```

---

## 12. Validate the Complete Environment

Run the complete validation:

```bash
./scripts/client-env/validate.sh
```

This executes the full demo validation, including:

1. Prerequisites and Docker configuration.
2. Client configuration and automated tests.
3. Application domain and API tests.
4. PostgreSQL availability.
5. BI database validation.
6. Integration validation.
7. Security permissions validation.
8. Bare Git repository validation.
9. Documentation completeness.
10. Local security configuration.

The expected result is:

```text
RESULT: PASSED
```

The validated baseline includes:

- 35 client environment tests.
- 14 Insurance Contracts application tests.
- 10 validation groups.

If any validation fails, inspect the corresponding script output before continuing.

---

## 13. Useful Commands

### Check running containers

```bash
docker compose \
  --env-file .env \
  -f infrastructure/docker/docker-compose.client.yml \
  ps
```

### View container logs

```bash
docker compose \
  --env-file .env \
  -f infrastructure/docker/docker-compose.client.yml \
  logs -f
```

### Validate BI

```bash
./scripts/client-env/validate-bi.sh
```

### Validate integrations

```bash
./scripts/client-env/validate-integrations.sh
```

### Validate security

```bash
./scripts/client-env/validate-security.sh
```

### Validate everything

```bash
./scripts/client-env/validate.sh
```

### Stop the environment

```bash
./scripts/client-env/down.sh
```

### Reset the environment

```bash
./scripts/client-env/reset.sh
```

**Warning:** Reset may remove local database state and synthetic data. Review the script before executing it if you have modified the environment or need to preserve local data.

---

## 14. Troubleshooting

### Docker permission denied

Check:

```bash
docker info
```

Resolve Docker access permissions according to your Linux environment and security policy.

### Docker Compose cannot find its configuration

Always specify the Compose file:

```bash
docker compose \
  --env-file .env \
  -f infrastructure/docker/docker-compose.client.yml \
  ps
```

Running `docker compose ps` from the repository root without `-f` may fail because the Compose file is not at the root.

### PostgreSQL is unavailable

Check:

```bash
docker compose \
  --env-file .env \
  -f infrastructure/docker/docker-compose.client.yml \
  logs postgres
```

Check readiness:

```bash
docker exec insurance-demo-postgres pg_isready
```

### BI database password errors

Verify that `.env` contains `BI_DB_PASSWORD` and that the same value is used when applying the security configuration.

If the password changes, reapply the security configuration:

```bash
./scripts/client-env/apply-security.sh
./scripts/client-env/validate-security.sh
```

### Python dependency errors

Synchronize both Python projects:

```bash
uv sync

uv sync --project \
  environments/clients/insurance-demo/repositories/insurance-contracts
```

### Git repositories are missing

Run:

```bash
./scripts/client-env/init-integrations.sh
./scripts/client-env/validate-integrations.sh
```

---

## 15. Expected Business Data

The BI environment uses synthetic insurance data.

The validated KPI baseline is:

| KPI | Expected value |
|---|---:|
| Active customers | 7 |
| Active contracts | 7 |
| Annual active premium | CAD 10,630 |
| Total claims | 8 |
| Submitted claim amount | CAD 38,750 |
| Approved claim amount | CAD 30,050 |

These values are based on the current seed data and BI views. If seed records or business definitions change, update the expected values and validation tests accordingly.

---

## 16. Security and Usage Boundaries

MVP 0 is a local development and demonstration environment.

The following restrictions apply:

- Synthetic data only.
- No production database connections.
- No production credentials.
- No unrestricted network access.
- BI access is read-only and limited to approved views.
- Application and BI resources are logically separated.
- Identity and team membership are simulated.
- Secrets remain outside source control.

The local identity implementation is a simulation, not a production identity provider.

---

## 17. Installation Completion Checklist

- [ ] Linux prerequisites installed.
- [ ] Docker Engine operational.
- [ ] Docker Compose operational.
- [ ] `uv` installed.
- [ ] Project repository available.
- [ ] `.env` configured and protected.
- [ ] Python dependencies synchronized.
- [ ] Docker infrastructure started.
- [ ] BI database initialized.
- [ ] Local Git repositories initialized.
- [ ] BI security configuration applied.
- [ ] Insurance Contracts API operational.
- [ ] Full environment validation successful.

**MVP 0 is ready when all checks pass and `./scripts/client-env/validate.sh` returns `RESULT: PASSED`.**

---

## 18. Next Development Phase

Once MVP 0 is operational, development can proceed to:

**MVP 1 — Agent Execution Foundation**

The first end-to-end demonstration will allow a developer to:

1. Define an agent declaratively in code.
2. Configure its permissions and lifecycle hooks.
3. Discover and invoke the agent from VS Code.
4. Execute it against the simulated insurance environment.
5. Inspect execution traces and artifacts through the Agent Platform portal.

MVP 0 remains an independent simulated client environment consumed by the platform through controlled integrations.

