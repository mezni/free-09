# Policy Engine — Agent Platform V0

## 1. Responsibility

The Policy Engine is the deterministic authorization authority for platform-mediated actions. It must not delegate authorization to an LLM, prompt, AgentSpec or framework.

## 2. Inputs

A decision request should include:
- verified principal `(issuer, subject)`;
- server-resolved tenant;
- roles/membership;
- agent and immutable revision digest;
- requested tool/action;
- repository identity and target;
- execution context and evidence;
- kill-switch state;
- applicable policy version.

Do not accept client-supplied identity or tenant as authoritative.

## 3. Outcomes

Minimum outcomes:
- `ALLOW`
- `DENY`
- `REQUIRE_APPROVAL`

Each decision includes a policy version, reason codes and relevant obligations. Avoid ambiguous boolean-only results.

## 4. Evaluation sequence

1. Validate request context.
2. Confirm tenant membership.
3. Check agent state and revision.
4. Check role and tool permission.
5. Check repository allowlist.
6. Check kill switch.
7. Check request/resource limits.
8. Evaluate path and change-risk rules.
9. Determine approval requirement.
10. Persist decision evidence where required.

## 5. Fail-closed behavior

Missing context, policy evaluation errors, unavailable mandatory policy data or unknown policy versions must not silently allow an action.

## 6. Policy versioning

Every decision records the policy version. Publication re-evaluates applicable rules and verifies that the approval's policy binding remains valid.

## 7. Separation from policy language

Rego files may express selected rules, but the platform's application contract remains authoritative. Do not allow policy bundles supplied by agents to execute as trusted policy.

## 8. Tests

Include allow/deny boundaries, cross-tenant access, kill switch, unknown tool, repository denial, approval-required changes, policy version drift and malformed inputs.
