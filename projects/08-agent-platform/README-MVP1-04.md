# Agent Platform — MVP1-04

Authentication & Trusted Tenant Context. This ZIP is an **incremental overlay**
for the existing `agent-platform` repository after MVP1-03. Extract it at the
repository root; do not extract it into a new nested folder.

## 1. Branch

```bash
git checkout -b feature/03-auth-tenant-context
```

## 2. Extract and install dependency

```bash
unzip -o ~/Downloads/agent-platform-mvp1-04.zip -d .
uv add --package agent-platform-control-plane 'PyJWT[crypto]>=2.10,<3'
uv sync --all-packages
```

The archive intentionally does not overwrite your existing `.env` or the
existing Settings class. Add the four settings documented in
`docs/04-security/authentication-and-tenant-context.md`, then wire them during
FastAPI startup as shown there. Mount `agent_platform.api.auth.router` to expose
the demo `/v1/auth/me` endpoint.

## 3. Run checks

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy apps/control-plane/src apps/runner/src apps/signer/src apps/cli/src
```

## 4. Demo endpoint

After wiring a local RSA public key and a trusted identity mapping, start the
API using your existing MVP1-01 command:

```bash
uv run --package agent-platform-control-plane uvicorn agent_platform.main:app --reload
```

Call:

```bash
curl -i http://127.0.0.1:8000/v1/auth/me \
  -H 'Authorization: Bearer <SIGNED_LOCAL_TEST_JWT>'
```

Expected response contains `issuer`, `subject`, `tenant_id`, and `roles`.
Requests without a bearer token return 401. A valid but unmapped identity
returns 403.

## 5. Security notes

- Do not add a development endpoint that signs arbitrary tokens.
- Keep the private signing key outside the API process and repository.
- Tenant and roles come from trusted server-side mapping, not request input.
- Continue to use MVP1-03 transaction-local PostgreSQL RLS context.
- This increment does not yet provide Entra ID discovery/JWKS rotation.

## 6. Commit

```bash
git add apps/control-plane docs/04-security README-MVP1-04.md
git commit -m "feat(mvp1-04): add OIDC authentication and trusted tenant context"
```
