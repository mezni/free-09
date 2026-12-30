#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"

cd "${ROOT_DIR}"

echo "== Platform Compose configuration =="

docker compose \
    --env-file .env \
    -f infrastructure/docker/docker-compose.platform.yml \
    config --quiet

echo "PASS: Docker Compose configuration"

echo
echo "== Platform PostgreSQL =="

docker exec agent-platform-postgres pg_isready

echo "PASS: PostgreSQL availability"

echo
echo "== Backend tests =="

uv run pytest backend/tests -v

echo
echo "== Frontend tests =="

pnpm --dir frontend test

echo
echo "== Frontend build =="

pnpm --dir frontend build

echo
echo "== Frontend lint =="

pnpm --dir frontend lint

echo
echo "MVP1-01 foundation validation PASSED"
