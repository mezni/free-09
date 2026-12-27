# Enterprise Agent Platform — Demo Architecture

## Runtime flow

1. A developer discovers or invokes an agent from VS Code through MCP.
2. The MCP Gateway translates MCP tool calls into HTTP requests.
3. The Platform API resolves the registered agent and authorizes the caller.
4. The Platform API loads enterprise standards and enforces mandatory rules.
5. The execution module launches the registered agent as a Python subprocess.
6. The audit module stores execution metadata and the result in SQLite.
7. The caller can retrieve the execution through the Platform API or MCP.

## Architectural boundaries

- **Platform API:** owns agent discovery, authorization, standards loading,
  execution orchestration and audit access.
- **MCP Gateway:** transport adapter only. It contains no policy or execution
  business rules.
- **Agent:** independent executable using JSON on stdin/stdout. It does not
  import platform internals.
- **Standards:** YAML configuration loaded by the platform.
- **Audit:** SQLite persistence behind a repository boundary.

## Design

The control plane is a modular monolith organized around domain capabilities
and application use cases. HTTP and MCP are entrypoint adapters. The agent
runtime is behind an execution adapter and can be replaced later.

## Demo security limitations

This is a local demonstration, not a production security boundary. It uses a
fixed demo identity, a local SQLite database and a subprocess runner. It does
not provide OIDC, delegated identity, tenant isolation, a hardened sandbox,
signed agent artifacts, secrets management, or production-grade static
analysis. Only trusted, reviewed agent code should be executed.

The entrypoint is resolved and constrained to the repository's `agents/`
directory. The caller cannot submit an executable path.
