# MVP1-02 Acceptance Checklist

- [ ] `uv sync --all-packages` succeeds.
- [ ] `uv run pytest` succeeds.
- [ ] `uv run ruff check .` succeeds.
- [ ] `uv run ruff format --check .` succeeds.
- [ ] `uv run mypy apps/control-plane/src apps/runner/src apps/signer/src apps/cli/src` succeeds.
- [ ] Domain tests cover creation, normalization, invalid values, and lifecycle transitions.
- [ ] Architecture test confirms domain imports do not cross into framework/outer layers.
- [ ] No database, HTTP endpoint, or authentication behavior has been added.
