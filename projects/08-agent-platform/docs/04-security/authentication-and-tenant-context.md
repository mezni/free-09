# MVP1-04 — Authentication & Trusted Tenant Context

## Objective

Establish a trusted identity boundary before exposing tenant-scoped application
operations. A tenant identifier and roles are resolved by the server from a
verified `(issuer, subject)` pair. Request payloads, query parameters, arbitrary
headers, and MCP arguments are never authoritative for tenant selection.

## Request flow

1. The client sends `Authorization: Bearer <JWT>`.
2. FastAPI extracts the bearer token.
3. `OidcTokenVerifier` verifies RS256 signature, issuer, audience, `exp`, and
   `iat`. The accepted algorithm is pinned by server configuration.
4. `StaticTenantResolver` maps the verified `(iss, sub)` pair to a tenant UUID
   and server-owned roles.
5. `IdentityContext` is passed to application use cases.
6. The persistence adapter starts a tenant transaction using the resolved
   `identity.tenant_id`; PostgreSQL RLS remains the final data-isolation layer.

## Trust rules

- Never read `tenant_id` from request data or caller-supplied headers.
- Never accept roles from request data or unverified token claims.
- Key identity mappings by both issuer and subject.
- An authenticated but unprovisioned identity receives HTTP 403.
- Missing/invalid/expired tokens receive HTTP 401.
- Missing auth configuration receives HTTP 503; fail closed.
- Do not log bearer tokens or private keys.
- Keep the signing private key outside the application. The API receives only
  the public key.
- The static resolver is a V0 bootstrap adapter. Replace it with a persistent
  identity/tenant directory adapter before multi-tenant production rollout.

## Local/test issuer

MVP1-04 deliberately uses a configured RSA public key and a local/test issuer.
This avoids making production authentication depend on an insecure development
token endpoint. Tests generate ephemeral RSA key pairs. No private key is
committed to the repository.

Example environment configuration:

```dotenv
OIDC_ISSUER=https://local-issuer.agent-platform.test
OIDC_AUDIENCE=agent-platform-control-plane
OIDC_PUBLIC_KEY_PEM="-----BEGIN PUBLIC KEY-----\n...\n-----END PUBLIC KEY-----"
IDENTITY_TENANT_MAPPINGS={"https://local-issuer.agent-platform.test":{"user-123":{"tenant_id":"00000000-0000-0000-0000-000000000001","roles":["platform_admin","agent_owner"]}}}
```

The mapping is trusted deployment configuration. For real deployments, store
it in the approved configuration/secret system and avoid long-lived manual
mapping files.

## Application wiring

At startup, construct the verifier and resolver from trusted settings and put
them on `app.state`:

```python
from agent_platform.security.configuration import build_tenant_resolver
from agent_platform.security.oidc import OidcTokenVerifier

app.state.oidc_token_verifier = OidcTokenVerifier(
    issuer=settings.oidc_issuer,
    audience=settings.oidc_audience,
    public_key_pem=settings.oidc_public_key_pem.replace("\\n", "\n"),
)
app.state.tenant_resolver = build_tenant_resolver(settings.identity_tenant_mappings)
```

Mount the demo identity router:

```python
from agent_platform.api.auth import router as auth_router

app.include_router(auth_router)
```

Add the following settings to the existing Settings class (do not replace the
existing settings or `.env` file):

```python
oidc_issuer: str
oidc_audience: str = "agent-platform-control-plane"
oidc_public_key_pem: str
identity_tenant_mappings: str
```

Use environment variables with the same names. Do not provide insecure default
keys or default tenant mappings.

## RLS integration

For every tenant-scoped use case, pass `IdentityContext` from the authenticated
request boundary. Open the PostgreSQL transaction with the tenant UUID from
that context and set `app.tenant_id` transaction-locally, using the
`tenant_transaction` helper delivered in MVP1-03. Never construct this value
from a request DTO.

The transaction-local setting must be applied on every transaction, including
when a connection is reused from the pool. Do not set a session-level tenant
variable.

## Limitations and next adapter

This increment uses a static public key and static identity mapping. It does
not yet implement OIDC discovery, remote JWKS retrieval/rotation, Entra ID
integration, group synchronization, SCIM, user provisioning UI, or step-up
authentication. The interface boundary allows those adapters to be added
without changing domain use cases.

## Acceptance checklist

- [ ] Invalid signature, issuer, audience, expiry, or algorithm is rejected.
- [ ] Missing bearer token is rejected.
- [ ] A valid but unmapped `(issuer, subject)` is denied.
- [ ] Same subject under a different issuer does not resolve.
- [ ] Tenant ID and roles are derived only from server configuration.
- [ ] Protected use cases receive immutable `IdentityContext`.
- [ ] Tenant-scoped database work uses the trusted tenant UUID in a
      transaction-local RLS context.
- [ ] No token, private key, or sensitive claim is written to logs.
