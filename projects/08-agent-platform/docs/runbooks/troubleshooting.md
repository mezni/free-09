# Troubleshooting — Agent Platform V0

This runbook will be expanded as implementation reveals concrete operational failure modes.

## Environment and dependencies

- Confirm the documented Python version.
- Confirm `uv --version`.
- Run `uv sync --all-packages`.
- Inspect lockfile consistency before changing dependencies.

## Docker Compose

- Validate configuration with `docker compose ... config`.
- Inspect service logs.
- Confirm PostgreSQL health before starting dependent services.
- Confirm Runner alone has Docker socket access.
- Do not solve sandbox failures by granting broader privileges.

## Authentication

- Check token issuer, audience, expiry and signature configuration.
- Confirm Mock OIDC configuration matches expected local profile.
- Never disable validation to work around a failing test.

## Tenant/RLS

- Confirm tenant context is set transaction-locally.
- Confirm the application role is not owner/superuser/BYPASSRLS.
- Reproduce with the real application DB role, not an admin connection.

## Approval

- Check expiry and action-binding values.
- A consumed approval cannot be reset or reused.
- If publication fails after consumption, use publication recovery.

## GitHub

- Verify App installation, repository allowlist and token permissions.
- Confirm repository rulesets permit only the intended automation branch.
- Check branch and PR idempotency before retrying.

## Audit

- Preserve original evidence before attempting repair.
- Run the offline verifier.
- Do not rewrite chain data to make verification pass.
- Escalate signature or checkpoint continuity failures as security incidents.
