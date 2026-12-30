# Repository File Structure — Agent Harness

> **Status:** Baseline (`docs/00-overview/repository-structure.md`)  
> **Companions:** `docs/00-overview/product.md`, `docs/00-overview/architecture.md`, `docs/01-domain/domain-and-data-model.md`  
> **Scope:** Monorepo layout aligned with the V0 thin vertical slice (`agent-dev` via `external_client_mcp`) and pluggable V1/Scale adapters behind `platform.yaml`.

---

## 1. Design Rules Embedded in This Tree

1. **Docs-first baseline:** Product, architecture, domain/RLS schema, replay evals, and API contracts live under `docs/`.
2. **Strict bounded contexts:** `registry/`, `policy/`, `execution/`, and `audit/` inside `apps/control-plane/src/agent_platform/` do not import one another across domain boundaries (enforced by AST tests in CI).
3. **No force-push or workflow-mutation drift:** GitHub branch pushes target `agent/<run_id>` only; `.github/workflows/**` edits are rejected at the gateway and gateway tokens omit `workflows` scope.
4. **Pluggable infra behind ports:** `WorkerRunner` (`docker_local`, `k8s_job`, `aca_jobs`, `ecs_batch`), `ObjectStore` / `WormAuditSink` (`local_jsonl` V0 fallback; **RustFS** after Object Lock verification, AWS S3 Object Lock, Azure Blob WORM), and `ExecutionPort` (`copilot_mcp`, `langgraph`, **Microsoft Agent Framework**).
5. **Client vs. tenant separation:** Each customer gets a dedicated deployment; internal teams (`app-team`, `bi-team`) are isolated via OIDC claims, PostgreSQL RLS, and storage prefixes.

---

## 2. Full Monorepo Tree

```text
agent-harness/
├── .github/
│   └── workflows/
│       ├── ci.yml                                      # ruff, AST Clean Arch, V0 replay evals, docker compose build
│       └── release-v1.yml                              # SBOM, CVE scan, image signing, profile-driven release
├── .vscode/
│   └── mcp.json                                        # VS Code / GitHub Copilot -> mcp-gateway config
├── docs/
│   ├── 00-overview/
│   │   ├── product.md                                  # Baselined product brief (personas, V0/V1/Scale, non-goals)
│   │   ├── architecture.md                             # Baselined V0 sequence, failure modes, adapter boundaries
│   │   └── repository-structure.md                     # This document
│   ├── 01-domain/
│   │   └── domain-and-data-model.md                    # Bounded contexts, RLS SQL, single-use approvals, audit chain
│   ├── contracts/
│   │   └── mcp-and-patch-api.md                        # submit_patch, tree_sha rules, 202/400/401/403/409/429 contract
│   ├── runbooks/
│   │   ├── v0-local-setup.md                           # Mock OIDC (requester/approver), pre-built sandbox, demo flow
│   │   └── deployment-profiles.md                      # docker_local, k8s_job, aca_jobs (separate guarantees), RustFS/cloud
│   ├── testing/
│   │   └── v0-policy-replay-evals.md                   # Tampered patch, workflow edit, expired/self/reused approval
│   └── adr/
│       ├── ADR-001-non-authoritative-frameworks.md
│       ├── ADR-002-action-bound-single-use-hitl.md
│       └── ADR-003-head-anchored-audit-and-storage.md
├── config/
│   ├── platform.example.yaml                           # Base infra contract (auth, workers, storage, orchestrators)
│   ├── profiles/
│   │   ├── v0-local.yaml                               # Mock OIDC, docker_local, local_jsonl + signed head
│   │   ├── client-onprem-rustfs.yaml                   # Sovereign/on-prem profile (post-Object-Lock validation)
│   │   └── client-azure-aca.yaml                       # ACA Jobs + Entra ID + Blob WORM profile
│   ├── guardrails/
│   │   └── runtime-rules.yaml                          # Default deny, path blocks (.github/workflows/**), budgets
│   └── policies/                                       # OPA/Rego rules
│       ├── tenant_isolation.rego
│       ├── sod_hitl.rego
│       └── anti_toctou.rego
├── agents/
│   ├── agent-dev.yaml                                  # V0 tool/policy profile for external_client_mcp
│   └── agent-bi.yaml                                   # V1 server-orchestrated BI profile (views/masking/caps)
├── apps/
│   ├── control-plane/
│   │   ├── pyproject.toml                              # uv-managed Python/FastAPI dependencies
│   │   └── src/
│   │       └── agent_platform/
│   │           ├── main.py                             # FastAPI composition root + wiring
│   │           ├── adapters.py                         # TokenVerifier, WorkerRunner, ObjectStore, WormAuditSink, ExecutionPort
│   │           ├── factory.py                          # Config-driven adapter resolution
│   │           ├── shared/                             # TenantCtx, error mapping, canonical SHA-256 helpers
│   │           ├── registry/                           # AgentSpec revisions, spec_digest, kill switch
│   │           │   ├── domain.py
│   │           │   ├── service.py
│   │           │   ├── repo_postgres.py
│   │           │   └── router.py
│   │           ├── policy/                             # PAP/PDP/PEP, SoD, budgets, atomic single-use approvals
│   │           │   ├── domain.py
│   │           │   ├── engine.py
│   │           │   ├── repo_postgres.py
│   │           │   └── router.py
│   │           ├── execution/                          # Patch worktree/tree_sha, 202/409, HookRunner, branch PR push
│   │           │   ├── domain.py
│   │           │   ├── orchestrator.py
│   │           │   ├── git_pr.py                       # Push to agent/<run_id> only; NO force push
│   │           │   ├── hooks.py
│   │           │   ├── repo_postgres.py
│   │           │   └── router.py
│   │           ├── audit/                              # Outbox, SHA-256 chain, signed head checkpoints
│   │           │   ├── domain.py
│   │           │   ├── service.py
│   │           │   └── repo_postgres.py
│   │           ├── providers/
│   │           │   ├── auth/
│   │           │   │   ├── mock_oidc.py                  # V0 requester + approver identities
│   │           │   │   ├── entra_id.py                   # V1 Entra ID / OIDC
│   │           │   │   └── oidc_generic.py
│   │           │   └── orchestrators/
│   │           │       ├── copilot_mcp_adapter.py
│   │           │       ├── langgraph_adapter.py
│   │           │       └── agent_framework_adapter.py    # Microsoft Agent Framework (successor to Semantic Kernel)
│   │           └── infrastructure/
│   │               ├── db/
│   │               │   └── postgres_rls.sql              # V0 schema with FORCE ROW LEVEL SECURITY
│   │               ├── messaging/
│   │                   ├── redis_cache.py              # Kill-switch invalidation & rate/budget counters
│   │                   └── broker.py                   # Optional async queue adapter
│   │               ├── storage/
│   │               │   ├── local_jsonl.py              # V0 fallback log + signed head checkpoint
│   │               │   ├── s3_compatible.py          # RustFS & AWS S3 Object Lock
│   │               │   └── azure_blob.py               # Azure Blob WORM (V1)
│   │               ├── workers/
│   │               │   ├── docker_runner.py            # V0 --network=none --read-only
│   │               │   ├── k8s_job_runner.py           # V1 Kubernetes Job
│   │               │   ├── aca_jobs_runner.py          # V1 Azure Container Apps Jobs
│   │               │   └── ecs_runner.py               # Scale AWS ECS/Batch
│   │               └── telemetry/
│   │                   └── otel.py
│   ├── mcp-gateway/
│   │   ├── pyproject.toml
│   │   └── src/
│   │       └── mcp_gateway/
│   │           ├── server.py                           # Tool allowlist, PII redaction, server-derived tenant_id
│   │           ├── patch_ingest.py                     # Diff validation, workflow-path block, server tree_sha
│   │           └── registry_client.py                  # Cached AgentSpec + kill-switch invalidation
│   └── web-portal/                                     # V1 modular React + TS + Vite + Tailwind + shadcn/ui (pnpm)
│       ├── package.json
│       └── src/
│           ├── shell/
│           ├── modules/
│           │   ├── dashboard/
│           │   ├── registry/
│           │   ├── runs/
│           │   ├── approvals/
│           │   ├── traces/
│           │   └── health/
│           └── shared/api/
├── worker/
│   ├── Dockerfile                                      # Pre-built test/lint deps (no runtime pip/uv network)
│   ├── isolated_pytest.py                              # Sandbox runner (--network=none, --read-only, no secrets)
│   └── bi_runner.py                                    # V1 bounded SQL / dbt check runner
├── infra/
│   ├── docker-compose.yml                              # V0 stack: Postgres, Redis, Control Plane, Gateway, Worker
│   ├── k8s/
│   │   └── worker-job-template.yaml                    # NetworkPolicy deny-all, seccomp, ResourceQuota, non-root
│   ├── azure/
│   │   └── aca-job-profile.bicep                       # V1 ACA VNet, egress firewall, managed identity notes
│   ├── rustfs/
│   │   └── init-buckets.sh                             # V1 candidate buckets + Object Lock validation script
│   └── scripts/
│       ├── demo_flow.sh                                # V0 end-to-end submit -> test -> approve -> PR -> verify
│       ├── reset_demo.sh
│       └── verify_chain_head.py                        # Verifies SHA-256 chain + signed head checkpoint
├── evals/
│   └── v0-replay-cases.jsonl                           # Tampered patch, workflow edit, expired/self/reused approval
├── tests/
│   ├── fixtures/
│   ├── test_clean_architecture_ast.py
│   ├── test_v0_replay_evals.py
│   └── test_rls_and_single_use_approvals.py
├── .gitignore
└── README.md
3. V0 Build Slice (Minimal Subset to Touch First)

If you want to stand up the V0 demo before wiring V1 modules, implement only these paths first:

docs/contracts/mcp-and-patch-api.md and docs/testing/v0-policy-replay-evals.md
apps/control-plane/src/agent_platform/infrastructure/db/postgres_rls.sql
apps/control-plane/src/agent_platform/providers/auth/mock_oidc.py
apps/control-plane/src/agent_platform/policy/ + execution/git_pr.py + audit/
worker/Dockerfile + worker/isolated_pytest.py + infra/scripts/verify_chain_head.py
tests/test_clean_architecture_ast.py + tests/test_v0_replay_evals.py

Everything under apps/web-portal/, agents/agent-bi.yaml, worker/bi_runner.py, infra/rustfs/, infra/azure/, and infra/k8s/ can stay stubbed or deferred until after V0 passes.
