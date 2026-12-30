# Security Model — Agent Platform

## 1. Security objective

Prevent an agent, model, IDE client or untrusted patch from bypassing platform authorization, accessing another tenant's data, escaping sandbox boundaries, publishing unauthorized changes or silently altering audit evidence.

## 2. Trust boundaries

1. IDE client and local developer environment: untrusted input boundary.
2. MCP/HTTP gateway: authenticated ingress boundary.
3. Control Plane: policy enforcement and workflow authority.
4. PostgreSQL: tenant data boundary enforced by forced RLS.
5. Runner: privileged host-side component allowed to invoke Docker.
6. Sandbox: untrusted execution boundary with no credentials/network.
7. GitHub: external publication boundary controlled through App credentials.
8. Signer: isolated audit-key boundary.

## 3. Security authorities

- Verified identity provider establishes principal identity.
- Control Plane resolves tenant membership and roles.
- Policy Engine decides whether actions are allowed or require approval.
- Runner enforces execution restrictions.
- GitHub repository rulesets enforce branch protections.
- Signer controls checkpoint signing key.

Models, prompts, AgentSpec declarations and agent frameworks are not authorities.

## 4. Identity and tenancy

Use identity `(issuer, subject)`. Validate token signature, issuer, audience and expiry before processing protected requests. Resolve tenant server-side. Apply RLS to tenant-owned tables and set tenant context transaction-locally.

Application DB role must not own protected tables, be superuser or have `BYPASSRLS`.

## 5. Separation of duties

The requester cannot approve their own execution. Approver must be authorized and belong to the same tenant. Compare issuer and subject, not display names.

## 6. Patch threat controls

Validate paths and resulting tree. Disable Git hooks and submodule processing in controlled worktree operations. Block `.github/**`, `CODEOWNERS`, submodule changes, symlinks and path traversal. Treat tests, build scripts and dependency manifests as high-risk changes requiring review.

## 7. Sandbox threat controls

Runner uses fixed job schema, pinned image and fixed command policy. Sandbox has no network, secrets, database, GitHub token or access to artifact storage. Apply non-root, read-only filesystem, dropped capabilities, no-new-privileges and resource/time limits.

Docker socket access is effectively host-root access and is restricted to Runner.

## 8. Approval threat controls

Approval binds to exact canonical arguments and server-generated patch/tree evidence. Consumption uses atomic conditional update. Revalidate before publication. Never reset `consumed_at` after a failed publication.

## 9. Audit threat controls and limitations

Use transactional outbox, ordered per-tenant hash chain and separate checkpoint signer. V0 is tamper-evident. A host administrator controlling all processes and local storage can undermine evidence beyond the last independently retained checkpoint. Do not call V0 WORM.

## 10. Operational controls

Secrets are not committed. Use least privilege, short-lived GitHub tokens, bounded request sizes, structured security logs, dependency pinning and reproducible builds. Security failures must fail closed.
