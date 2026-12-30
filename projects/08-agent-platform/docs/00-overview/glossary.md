# Glossary — Agent Platform

| Term | Definition |
|---|---|
| Client | Customer organization receiving a dedicated platform deployment. |
| Tenant | Team-level logical isolation boundary inside one client deployment. |
| User identity | Verified principal identified by issuer and subject. |
| Agent | Logical governed capability exposed to authorized consumers. |
| AgentSpec | Declarative, validated definition of an agent and its requested capabilities. |
| Agent revision | Immutable version of an AgentSpec. |
| `spec_digest` | Server-computed digest identifying the exact AgentSpec revision. |
| Tool | A callable capability exposed through a platform interface. |
| MCP | Model Context Protocol used by an external client to discover and invoke tools. |
| Control Plane | Application responsible for platform workflows and authorization decisions. |
| Execution | A platform-tracked instance of a requested operation. |
| Run | In this V0 documentation, the execution identifier used in branch and audit correlation; avoid creating a separate concept unless implementation requires it. |
| Patch | Proposed repository change submitted for controlled validation. |
| Base SHA | Commit identifier against which a patch is validated. |
| Tree SHA | Git tree identifier computed after applying the patch in a controlled worktree. |
| Policy decision | Deterministic allow, deny or require-approval outcome with reasons and policy version. |
| Approval | Single-use authorization bound to one exact action and its evidence. |
| Separation of Duties (SoD) | Requester and approver must be distinct identities. |
| Runner | Separate process that launches sandbox jobs. |
| Sandbox | Isolated container that executes a fixed, constrained job. |
| Audit event | Structured evidence of a significant action, decision or refusal. |
| Outbox | Durable event record committed in the same transaction as a business state change. |
| Hash chain | Ordered audit structure where each event commits to the preceding hash. |
| Checkpoint | Signed statement of an audit chain position and hash. |
| Signer | Separate process that signs audit checkpoints. |
| Audit verifier | Offline tool that validates event sequence, hash links and checkpoint signatures. |
| WORM | Write Once Read Many storage guarantee; not provided by V0. |
| Kill switch | Platform-controlled mechanism that disables an agent or capability. |
| Ruleset | GitHub repository policy controlling branch and review protections. |
