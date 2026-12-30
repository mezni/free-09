# Identity and Access — Agent Platform

## 1. V0 authentication

V0 uses Mock OIDC for local development and deterministic tests. It must exercise the same token-validation and identity-context interfaces expected from a production OIDC provider.

Production Entra ID/OIDC is deferred.

## 2. Principal identity

Represent a principal using:
- `issuer`
- `subject`

Do not use email or display name as the stable security identity.

## 3. Token validation

Before protected request processing:
1. Validate signature using configured trusted key material.
2. Validate issuer.
3. Validate audience.
4. Validate expiry and applicable time claims.
5. Validate required subject and claims.
6. Reject malformed, expired or untrusted tokens.

## 4. Tenant resolution

Tenant membership is resolved from verified claims or a server-side membership mapping. Never trust `tenant_id` from body, query, header or MCP arguments.

A request context carries the verified principal, resolved tenant, roles and correlation identifiers.

## 5. Authorization

Authentication establishes who the caller is. Policy authorization decides whether that principal can perform the requested action.

Check:
- tenant membership;
- role and permission;
- agent visibility and ownership;
- tool allowlist;
- repository allowlist;
- kill switch;
- policy version and applicable guardrails.

## 6. Roles

V0 should begin with the minimum roles required by the workflow, such as `developer`, `agent_owner`, `approver` and `platform_admin`. Exact role-to-permission mapping must be explicit and tested before implementation.

Avoid granting broad permissions implicitly through role inheritance.

## 7. Separation of duties

Requester and approver must be different `(issuer, subject)` identities. Approver must be in the same tenant and satisfy the required permission.

## 8. Database enforcement

Use forced PostgreSQL RLS for tenant-owned tables. The application DB role is not owner, superuser or `BYPASSRLS`. Set tenant context with transaction-local settings and test connection-pool reuse.

## 9. Future production identity

Production OIDC/Entra ID, step-up authentication and enterprise provisioning are future increments. They must implement the same identity and authorization contracts without moving authorization authority into the identity provider.
