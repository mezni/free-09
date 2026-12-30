# Quality Gates

Required for each change:

1. Add or update automated tests.
2. `uv run pytest`
3. `uv run ruff check .`
4. `uv run ruff format --check .`
5. `uv run mypy apps/control-plane/src apps/runner/src apps/signer/src apps/cli/src`

CI uses read-only repository permissions. Do not add deployment credentials or secrets
to pull-request workflows.
