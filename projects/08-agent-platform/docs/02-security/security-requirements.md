# Security Requirements — Agent Platform V0

| ID | Requirement | Verification |
|---|---|---|
| SEC-001 | Validate token signature, issuer, audience and expiry | Authentication tests |
| SEC-002 | Resolve tenant server-side | Forged tenant input tests |
| SEC-003 | Enable and FORCE RLS on tenant tables | Schema inspection and cross-tenant tests |
| SEC-004 | Application role cannot bypass RLS | Role privilege tests |
| SEC-005 | Enforce tool and repository allowlists | Policy tests |
| SEC-006 | AgentSpec cannot grant its own permissions | Registry/policy tests |
| SEC-007 | Block `.github/**` changes | Patch tests |
| SEC-008 | Block CODEOWNERS, submodules, symlinks and traversal | Patch tests |
| SEC-009 | Disable Git hooks and submodule processing | Worktree integration tests |
| SEC-010 | Sandbox has no network or secrets | Container inspection and adversarial test |
| SEC-011 | Sandbox has resource/time limits | Runner tests |
| SEC-012 | Requester cannot approve own execution | Approval tests |
| SEC-013 | Approval is bound to exact action/evidence | Canonical binding tests |
| SEC-014 | Approval consumption is atomic and single-use | Concurrent transaction test |
| SEC-015 | Revalidate policy and tree before publish | TOCTOU tests |
| SEC-016 | GitHub publication uses short-lived App token | Adapter tests |
| SEC-017 | No force push; publish only agent branch | GitHub integration tests |
| SEC-018 | Outbox and state change commit atomically | Transaction integration test |
| SEC-019 | Signer key is unavailable to Control Plane | Deployment/config review |
| SEC-020 | Audit chain and signatures are independently verifiable | Offline verifier tests |
| SEC-021 | V0 is not represented as WORM | Documentation review |
| SEC-022 | Significant refusals are auditable | Policy/audit tests |

Security requirements are release gates, not optional quality enhancements.
