#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${ROOT_DIR}"

PROJECT_NAME="${COMPOSE_PROJECT_NAME:-$(basename "${ROOT_DIR}" | tr '[:upper:]' '[:lower:]' | tr -c '[:alnum:]' '-')}"

echo "[1/4] Stopping POC stack and removing volumes (audit, db-bi, git-bare)..."
docker compose down -v --remove-orphans

# Garde-fou : si des volumes nommés subsistent avec un préfixe différent, on ne force que ceux du projet
for suffix in audit_data bi_data git_bare_data; do
  vol="${PROJECT_NAME}_${suffix}"
  if docker volume inspect "${vol}" >/dev/null 2>&1; then
    docker volume rm "${vol}" >/dev/null || true
  fi
done

echo "[2/4] Clearing local workspace artifacts (if any)..."
rm -rf infra/git-bare/* var/audit/* 2>/dev/null || true

echo "[3/4] Recreating bare Git repo and starting fresh services..."
docker compose up -d --wait

echo "[4/4] Verifying health and empty/fresh audit state..."
curl -sf http://localhost:8000/health >/dev/null
curl -sf http://localhost:8080/health >/dev/null
docker compose exec -T control-plane sh -c 'test ! -f /var/lib/agent-poc/audit.jsonl || echo "audit.jsonl present"'

echo "OK: POC environment reset and ready for ./infra/scripts/demo_flow.sh"

