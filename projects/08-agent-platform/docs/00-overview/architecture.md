# Architecture — Agent Platform

**Status:** V0 architecture baseline  
**Style:** Modular Monolith + Clean Architecture

## 1. Core principle

AI models and agent frameworks may reason and propose actions, but the platform remains responsible for authorization, execution boundaries, approvals and audit evidence.

## 2. Logical architecture

```text
VS Code + GitHub Copilot
          |
       MCP client
          |
          v
+-----------------------------------+
| Control Plane                     |
| HTTP Gateway | MCP Gateway        |
| Authentication / Tenant Context   |
| Registry | Policy | Execution     |
| Approval | Audit Outbox            |
+-----------------------------------+
       |              |
       |              +----> PostgreSQL (RLS)
       |
       +---- controlled job contract ----> Runner process
                                              |
                                              v
                                      isolated sandbox
                                      (no network/secrets)

Audit outbox / chain state ----> Signer process
                                      |
                                      v
                               Signed checkpoints

Control Plane ---- GitHub App ----> agent/<run_id> branch + PR
```

## 3. Deployable processes

### Control Plane
A single FastAPI application containing business modules and inbound HTTP/MCP gateways. It owns application workflows and database transactions.

### Runner
A separate process that accepts a fixed job schema and launches a constrained sandbox. Only the Runner receives Docker socket access.

### Signer
A separate process that creates signed audit checkpoints. Its private key is not accessible to the Control Plane.

### Sandbox
An on-demand container, not a persistent service. It executes a fixed test job with no network, credentials or access to platform infrastructure.

## 4. Business modules

- Registry: AgentSpec validation, revisions, digest and kill switch.
- Policy: deterministic authorization, repository/tool allowlists and guardrails.
- Execution: patch workflow, state transitions, sandbox coordination and publication.
- Audit: event contracts, outbox coordination and chain evidence.

Each context has `domain/`, `application/` and `infrastructure/` layers. Gateways are inbound adapters and call application use cases.

## 5. Identity and tenancy

A client receives a dedicated deployment, database, secrets and audit store. A tenant represents a team within that deployment.

The user identity is derived from a verified OIDC token. Tenant context is resolved server-side from verified claims or a server-side mapping. Tenant IDs supplied by request bodies, headers or MCP arguments are never authoritative.

PostgreSQL tables containing tenant data use enabled and forced RLS. The application role is not table owner, superuser or `BYPASSRLS`. Tenant context is set transaction-locally to prevent connection-pool leakage.

Requester and approver are distinct `(issuer, subject)` identities and must belong to the same tenant.

## 6. V0 execution sequence

1. Verify token signature, issuer, audience and expiry.
2. Resolve user, tenant and roles server-side.
3. Check kill switch, tool permission, repository allowlist, budgets and request limits.
4. Validate base SHA reachability and patch paths.
5. Apply patch in a controlled worktree with hooks and submodules disabled.
6. Compute patch hash and resulting tree SHA server-side.
7. Evaluate deterministic policy.
8. Run tests through the Runner in an isolated sandbox.
9. If tests pass, create an approval bound to the exact action and evidence.
10. A different authorized user approves.
11. Atomically consume the approval.
12. Revalidate policy, identity, expiry, tree SHA, policy version and AgentSpec digest.
13. Publish only to `agent/<run_id>` and create a PR.
14. Record events and produce a signed checkpoint.

## 7. GitHub security

Use a GitHub App with short-lived installation tokens. Fetch requires `contents:read`; publication requires the minimum `contents:write` and `pull_requests:write` permissions. Do not grant `workflows`.

`contents:write` is not inherently branch-limited. Repository rulesets must restrict the App to `agent/**`, protect base branches and require human review and up-to-date checks.

Never force-push. Block `.github/**`, `CODEOWNERS`, submodule changes, new or modified symlinks and path traversal. Evaluate the resulting tree diff, not only patch text.

Customer CI on agent branches must not expose sensitive secrets. Use read-only `GITHUB_TOKEN`, exclude `agent/**` from cloud OIDC trust and avoid persistent self-hosted runners for untrusted code.

## 8. Sandbox security

The caller cannot select image, mounts, command or Docker flags. The Runner uses a pinned image and fixed job contract.

Sandbox controls:
- `--network=none`
- `--read-only`
- `--cap-drop=ALL`
- `--security-opt=no-new-privileges`
- non-root user
- CPU, memory, PID and timeout limits
- bounded temporary storage
- no secrets, DB, artifact-store or GitHub access

Logs and reports are untrusted, bounded and treated as plain text.

## 9. Approval integrity

Approval binds at least: approval ID, run ID, tenant, requester and approver identities, tool, canonical argument hash, repository, base branch/SHA, server-computed patch hash, tree SHA, policy version, AgentSpec digest and expiry.

Consumption is an atomic conditional database update. At most one concurrent consumer succeeds. A consumed approval is never reusable, even if publication subsequently fails.

## 10. Audit

Audit events are written through an outbox in the same database transaction as the corresponding state change. A single writer per tenant appends sequence numbers and hash links:

`SHA-256(previous_hash || canonical_event)`

The separate Signer verifies extension of the prior signed checkpoint and signs the new checkpoint. A checkpoint is produced at the end of every run. An offline verifier checks sequence, links and signatures.

V0 is tamper-evident, not WORM. A host administrator controlling all V0 processes and storage may remove events newer than the last checkpoint or rewrite local state. V1 may add external KMS/HSM and independently controlled immutable storage.

## 11. V0 exclusions

No portal, Redis, broker, BI agent, server-side orchestration, LangGraph/Microsoft Agent Framework adapter, Kubernetes/ACA/ECS worker, cloud object storage or server-side LLM call.

## 12. Non-negotiable invariants

- Platform policy is the authorization authority.
- Client-supplied tenant identifiers are not trusted.
- Agent configuration cannot grant itself privileges.
- Requesters cannot approve their own runs.
- Approval is action-bound and single-use.
- Sandbox has no platform secrets or network.
- Publication is revalidated immediately before push.
- Signer key is isolated from Control Plane.
- Refusals and meaningful decisions are auditable.
