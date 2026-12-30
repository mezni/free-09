# Bounded Contexts — Agent Platform

## Registry
Owns agent identity, AgentSpec validation, immutable revisions, digest and kill switch. It does not decide whether a user may invoke a tool; that is Policy's responsibility.

## Policy
Owns deterministic authorization and guardrail decisions. Inputs include verified identity context, tenant, agent revision, requested tool/action, repository context and current policy version. It does not execute patches.

## Execution
Owns the execution aggregate, workflow state machine, patch lifecycle, sandbox coordination, approval orchestration and publication workflow. It invokes policy through an application contract and external systems through ports.

## Audit
Owns event contracts, outbox processing coordination, chain evidence and checkpoint metadata. Signing keys are owned by the separate Signer process.

## Shared kernel
Keep shared code small: identifiers, clocks, transaction contracts, tenant context types and common primitives. Avoid shared business entities that blur ownership.

## Communication rules
- Cross-context calls use application interfaces or explicit contracts.
- No context imports another context's infrastructure.
- Cross-process Runner and Signer communication uses versioned, validated contracts.
- External integrations remain adapters behind ports.
