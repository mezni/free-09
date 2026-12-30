# Deployment Profiles — Agent Platform

## 1. Purpose

Profiles select supported implementations and operational settings for a deployment. They do not define or disable core security invariants.

## 2. V0 local profile

Expected components:
- PostgreSQL;
- Control Plane;
- Runner;
- Signer;
- local artifact/audit storage;
- on-demand sandbox containers.

No Redis, message broker, portal or cloud worker is required.

## 3. Configuration principles

- Validate configuration at startup.
- Reject unknown or invalid security-sensitive settings.
- Keep secrets out of committed YAML.
- Use explicit defaults and document them.
- Do not allow profiles to disable authentication, tenant isolation, approval, sandbox restrictions or audit requirements.

## 4. Future profiles

Future production profiles may introduce Entra ID/OIDC, external secret management, KMS/HSM, external immutable audit storage and managed compute. Each requires a separate design and security review.

## 5. Profile validation

Test missing required values, invalid URLs, unsupported adapters, unsafe sandbox options and attempts to disable mandatory controls.
