# Identity and Access Management

| Field | Value |
|---|---|
| Document ID | AP-SEC-002 |
| Version | 1.0.0 |
| Status | Draft |
| Owner | Security / Platform |
| Last updated | 2026-12-28 |

## 1. Identity architecture

Use an external OpenID Connect identity provider for human authentication. Entra ID is the target enterprise provider. MVP 0 uses a local OIDC-compatible adapter that implements the same claims and trust contract; it is not a custom production identity system.

The platform validates tokens and maps the external subject to a platform user. It then resolves tenant, team, role, and resource scope from platform-managed membership data.

## 2. Human and workload identities

- **Human identity:** represents the person initiating or approving an operation.
- **Workload identity:** represents API, worker, runtime, connector, or other service.
- **External integration identity:** represents a narrowly scoped identity used to access GitHub or another provider.

Do not reuse a human token as a broad service credential. Do not expose privileged user tokens to an agent process.

## 3. Authentication requirements

- Validate issuer, audience, signature, expiry, not-before, and relevant nonce/state for interactive flows.
- Use secure browser session handling and CSRF protection where cookies are used.
- Support token rotation and revocation strategy.
- Reject missing, malformed, expired, or invalid credentials.
- Return `401 Unauthorized` for unauthenticated requests.
- Avoid logging bearer tokens or identity assertions.

## 4. Authorization model

Authorization is evaluated using:
- principal identity;
- tenant membership;
- team membership;
- resource ownership and audience;
- role and delegated permissions;
- requested action;
- policy and risk classification.

Roles are not sufficient on their own: resource scope and policy must also be evaluated. The platform must apply authorization to API operations, MCP tools, agent invocation, execution access, trace streaming, artifact access, approvals, and publication.

## 5. Team context

The server resolves active tenant/team context from trusted membership and resource relationships. Client-supplied identifiers cannot elevate scope. Every operation must validate that the principal is permitted to act in the resolved context.

## 6. Service authentication

Use workload identity or mutually authenticated service communication where supported. Local development may use generated, non-production credentials stored outside source control. Production secrets belong in a managed secret store such as Azure Key Vault.

## 7. Delegated provider access

Provider access must be scoped to approved repositories/resources and operations. The platform resolves credentials server-side. GitHub App installation permissions and GitHub Copilot SDK authentication are separate concerns and must be validated independently.

Do not assume a generic GitHub App installation token authenticates the Copilot SDK. Before pilot deployment, validate supported SDK authentication modes, organization policy, user consent, licensing, and billing.

## 8. Authorization outcomes

- `401`: missing or invalid authentication.
- `403`: authenticated principal lacks required authorization or policy permission.
- `404`: may be used to avoid disclosing existence of out-of-scope resources, consistently with API policy.
- `409`: state conflict such as stale approval digest or invalid transition.

## 9. Audit

Record principal, tenant/team, action, target resource, decision, policy version, correlation/execution ID, timestamp, and relevant reason code. Avoid storing secrets or unnecessary personal data.
