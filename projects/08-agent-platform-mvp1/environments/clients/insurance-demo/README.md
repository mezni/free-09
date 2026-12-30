# Insurance Demo Client Environment

## Purpose

This directory defines the simulated environment of an insurance company
used to demonstrate and validate Agent Platform.

The environment is synthetic and must never connect to production systems.

## Tenant

- Tenant ID: `insurance-demo`
- Isolation model: logical
- Teams: `app`, `bi`
- Data classification: synthetic

## Teams

| Team | Purpose | Repository |
|---|---|---|
| app | Application engineering | insurance-contracts |
| bi | Business intelligence | insurance-bi |

## Configuration

- `client.yaml`: client and tenant configuration.
- `teams/app.yaml`: application engineering team.
- `teams/bi.yaml`: BI team.

## Local infrastructure

PostgreSQL is provisioned through:

`infrastructure/docker/docker-compose.client.yml`

The database schema and sample data will be introduced in a later step.

## Start

From the repository root:

```bash
cp .env.example .env
