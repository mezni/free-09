# Build Plan — Agent Harness V0

> **Status:** Draft (`docs/03-delivery/build-plan.md`)
> **Companions:** `product.md`, `architecture.md`, `domain-and-data-model.md`, `api-contract.md`
> **Goal:** A VS Code user submits a fix, it is tested in a sandbox, a second person approves it, a PR opens, and the audit chain verifies.

---

## 1. Rules

- One milestone at a time. Each ends with a runnable demo and tests passing in CI.
- Every endpoint writes its audit event to the outbox from the day it exists.
- No portal, `agent-bi`, Redis, cloud adapters or server-side LLM calls.
- A change to a documented decision updates the document in the same PR.

## 2. Repository layout

```text
agent-harness/
  apps/
    control-plane/src/agent_platform/{gateway,registry,policy,execution,audit}/
    runner/
    signer/
    cli/
  config/
    platform.yaml
    profiles/local.yaml
    policies/*.rego
  migrations/
  infra/
    docker-compose.yml
    sandbox/Dockerfile
    scripts/{demo_flow.sh,mint_token.py,verify_audit_chain.py}
  tests/{unit,integration,security}/
  docs/
  pyproject.toml          # uv workspace
```

Stack: Python, FastAPI, the official MCP SDK, PostgreSQL 16, Alembic, OPA, pytest, ruff, a type checker.

## 3. Local environment (`docker-compose.yml`)

| Service | Access it needs |
| :--- | :--- |
| `postgres` | Own volume |
| `mock-oidc` | Test signing key |
| `opa` | `config/policies` (read-only) |
| `control-plane` | GitHub App key, artifact volume, checkpoint volume (read-only) |
| `runner` | Docker socket, internal network only |
| `signer` | Signing key volume, checkpoint volume (read-write) |

- Publish only the control plane and mock OIDC, both on `127.0.0.1`.
- The runner copies the tree into a new per-run volume, mounts it read-only in the sandbox, then deletes it. No host paths are used.
- Migrations create `harness_app` and `harness_audit`. The services log in as separate users granted one role each.

---

## 4. Milestones

### M0 — Prove the risky assumption, set up the base

**Build**
- Throwaway MCP server with a `submit_patch` tool that saves what it receives.
- Repository skeleton, compose file with `postgres` and `mock-oidc`, CI with ruff, type check and pytest.
- A small Python test repository with a pytest suite.

**Done when**
- [ ] VS Code with Copilot lists the tool and calls it with a token.
- [ ] Patches of about 10, 100 and 500 changed lines are compared byte for byte with `git diff`.
- [ ] A decision is recorded: patches over a stated size go through `harness submit`.

### M1 — Submit, test, get a result

**Before starting:** write `docs/02-api/policy-and-config.md` (`AgentSpec`, `platform.yaml`, budgets, Rego rules).

**Build**
- Schema and RLS migrations, seed data for one tenant, spec, policy version and repository.
- Token verification, `POST /v1/runs`, `GET /v1/runs/{id}`, idempotency, problem responses.
- Server-side tree construction and path rules.
- Runner and pinned sandbox image with all test dependencies.
- MCP `submit_patch` and `get_run`, plus `harness submit` and `harness status`.

**Done when**
- [ ] A good patch reaches `PENDING_APPROVAL` and a failing one reaches `TEST_FAILED`.
- [ ] `.github/` edits, symlinks, submodules and cross-tenant reads are refused.
- [ ] The sandbox cannot reach the network, write outside `tmpfs` or exceed its time limit.
- [ ] `test_schema.sh` checks run in CI.

In M1 the repository may be a local bare Git repository behind the `GitProvider` port.

### M2 — Approval

**Build**
- Approval creation, list, read and decision endpoints.
- Atomic consume, expiry, policy and spec drift, risk flags.
- `harness approvals` commands.

**Done when**
- [ ] Self-approval and a missing role return `403`.
- [ ] Reused, expired, drifted or mismatched approvals return `409`.
- [ ] Concurrent decisions produce one winner.
- [ ] A Copilot-scoped token is refused on every approval endpoint.

### M3 — Publish the pull request

**Build**
- GitHub provider with short-lived installation tokens, separate for read and write.
- Commit from the approved tree, push to `agent/<run_id>`, open the PR.
- `PUBLISH_FAILED` and `PR_PENDING` handling, recovery after a restart.

**Done when**
- [ ] The pushed commit has parent `base_sha` and tree `tree_sha`.
- [ ] The GitHub checklist (section 5) is verified on the test repository.
- [ ] Killing the service during publishing leaves no duplicate push or PR.
- [ ] A rejected push requires a new run and approval.

### M4 — Verifiable audit

**Build**
- Audit writer per tenant, signer, checkpoints at the end of every run.
- `verify_audit_chain.py`.

**Done when**
- [ ] A full run verifies.
- [ ] An edited, removed or rewritten event fails verification.
- [ ] The control plane cannot read the signing key or write checkpoints.

### M5 — Demo and acceptance

**Build**
- `demo_flow.sh`, gateway budgets, sandbox runtime caps, kill switch test.
- `README.md` quick start.

**Done when**
- [ ] All security replay cases in `architecture.md` section 9 pass.
- [ ] A second person follows the README on a clean machine and completes the flow.
- [ ] p95 policy check latency is measured and recorded.
- [ ] Known limits are stated in the demo: Copilot can act outside the gateway, and V0 audit is not WORM.

---

## 5. GitHub setup checklist

Rulesets and protected environments on private repositories depend on your GitHub plan. Check this first.

- [ ] GitHub App installed on the test repository only.
- [ ] Permissions limited to `contents` and `pull_requests`. No `workflows`.
- [ ] Ruleset stops the App creating or updating any branch outside `agent/**`, verified by a refused push.
- [ ] Base branch requires a PR, a human review and up-to-date status checks.
- [ ] No sensitive repository or organization secrets reachable from `agent/**`.
- [ ] Deployment secrets sit in environments restricted to protected branches.
- [ ] Default `GITHUB_TOKEN` permission is read-only.
- [ ] Cloud OIDC trust excludes `agent/**`.
- [ ] No persistent self-hosted runner executes agent branches.

## 6. Risks

| Risk | Response | Checked in |
| :--- | :--- | :--- |
| Copilot corrupts patches sent as tool arguments | CLI submission | M0 |
| VS Code agent session does not receive the MCP server | Environment-variable configuration | M0 |
| Sandbox lacks a dependency | Build images per repository | M1 |
| Docker socket in the runner | No public port, fixed job schema, dedicated machine for shared demos | M1 |
| GitHub plan lacks required protections | Public test repository or a plan that has them | M3 |

## 7. After V0

Order by the first client's needs: Entra ID, then Azure DevOps if required at launch, external audit key and WORM storage, deployment packaging, portal, `agent-bi`.
