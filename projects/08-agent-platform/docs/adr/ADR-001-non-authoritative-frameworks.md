# ADR-001 — AI Frameworks Are Non-Authoritative

**Status:** Accepted for V0

## Context

Agent frameworks and models can reason, plan and propose tool calls, but their output is probabilistic and cannot establish enterprise authorization.

## Decision

All authorization, policy evaluation, execution boundaries, approvals and audit evidence are enforced by platform-controlled components outside the model/framework.

## Consequences

- Frameworks are replaceable adapters, not security authorities.
- AgentSpec cannot grant effective permissions.
- Policy Engine is deterministic and authoritative.
- V0 does not require server-side LLM calls.
