# Threat Model — Agent Platform V0

## Scope

Threat model for IDE/MCP ingress, Control Plane, PostgreSQL, Runner, sandbox, GitHub publication and audit signer.

## Assets

- Tenant data and AgentSpecs.
- Repository contents and credentials.
- Approval decisions.
- Execution artifacts and logs.
- GitHub installation credentials.
- Audit events and signing key.
- Platform availability and resource budgets.

## Threat actors

- Malicious or compromised developer account.
- Malicious agent definition or prompt.
- Compromised IDE client.
- Malicious patch or repository content.
- Cross-tenant user.
- Compromised dependency or sandbox workload.
- Misconfigured administrator.
- Host administrator (partially outside V0 protection guarantees).

## Threat scenarios and controls

| Threat | Primary controls |
|---|---|
| Forged/expired token | Signature, issuer, audience and expiry validation |
| Tenant ID spoofing | Server-side tenant resolution and forced RLS |
| Cross-tenant DB access | RLS, restricted DB role and transaction-local context |
| Agent self-authorization | Policy authority outside AgentSpec |
| Unauthorized MCP tool | Authentication and per-action policy |
| Patch path traversal | Canonical path validation and controlled worktree |
| Symlink/submodule abuse | Reject new/modified symlinks and submodule changes |
| CI secret exfiltration | No secrets on untrusted branches, read-only token, no OIDC trust |
| Sandbox escape | Minimal image, no network/secrets, resource limits, host isolation |
| Approval replay | Atomic single-use consumption |
| Self-approval | Compare requester and approver issuer/subject |
| TOCTOU patch change | Bind approval to server-computed tree SHA and revalidate |
| GitHub branch abuse | Rulesets, protected base branches and no force push |
| Audit event tampering | Hash chain and separate signed checkpoints |
| Signer key compromise | Separate process and restricted key access |

## Residual risks

V0 local audit storage does not protect against a malicious host administrator who controls all processes and storage. Docker socket access is highly privileged and must remain isolated to Runner. External GitHub and identity-provider availability remain dependencies.

## Required verification

Every listed threat must map to a test, configuration assertion or documented operational verification. Record residual risks rather than claiming complete elimination.
