# V0 Local Setup Runbook

**Status:** Draft baseline; commands are finalized with MVP1-01 and infrastructure increments.

## 1. Prerequisites

Linux host with Git, Python version specified by the repository, `uv`, Docker Engine and Docker Compose plugin.

## 2. Clone and initialize

```bash
git clone <repository-url> agent-platform
cd agent-platform
uv sync --all-packages
```

The root workspace and package membership are established in MVP1-01.

## 3. Configuration

```bash
cp config/platform.example.yaml config/platform.local.yaml
```

Populate local-only values using the documented development secrets mechanism. Do not commit local configuration or credentials.

## 4. Validate Compose

```bash
docker compose -f infra/docker-compose.yml config
```

## 5. Start services

```bash
docker compose -f infra/docker-compose.yml up --build
```

## 6. Run tests

```bash
uv run pytest
```

Use the project-defined lint and formatting commands from the development guide.

## 7. Stop services

```bash
docker compose -f infra/docker-compose.yml down
```

Use the reset script only when its data-loss behavior is understood:

```bash
bash infra/scripts/reset_demo.sh
```

## 8. Security note

This runbook is a local development baseline, not a production deployment guide. Do not expose local services publicly or use production credentials in the demo environment.
