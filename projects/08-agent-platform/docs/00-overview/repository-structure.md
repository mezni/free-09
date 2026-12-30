# Repository Structure

```text
agent-platform/
├── .github/workflows/ci.yml
├── apps/
│   ├── control-plane/
│   │   ├── pyproject.toml
│   │   ├── src/agent_platform/
│   │   └── tests/
│   ├── runner/
│   │   ├── pyproject.toml
│   │   └── src/agent_platform_runner/
│   ├── signer/
│   │   ├── pyproject.toml
│   │   └── src/agent_platform_signer/
│   └── cli/
│       ├── pyproject.toml
│       └── src/agent_platform_cli/
├── docs/
├── infra/docker-compose.yml
├── .env.example
├── .gitignore
├── README.md
└── pyproject.toml
```

## Boundary rules

- The Control Plane owns HTTP/API composition.
- Runner is a separate process boundary and must not receive Control Plane secrets.
- Signer is a separate process boundary; its future private key must never be readable
  by the Control Plane or Runner.
- CLI is a client/operator interface and does not bypass server-side authorization.
- PostgreSQL is provisioned for local development; no application persistence is
  implemented in this increment.
