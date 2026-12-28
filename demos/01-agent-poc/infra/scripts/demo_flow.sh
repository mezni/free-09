#!/usr/bin/env bash
set -euo pipefail

CP_URL="${CONTROL_PLANE_URL:-http://localhost:8000}"

echo "[1/4] Healthcheck"
curl -sf "${CP_URL}/health" >/dev/null

echo "[2/4] Nominal BI (read-only + LIMIT + PII masking)"
curl -sf -X POST "${CP_URL}/mcp/call" \
  -H "Content-Type: application/json" \
  -H "X-Agent-Role: analyst" \
  -H "X-Tenant-Id: team-bi" \
  -d '{"tool":"bi_query","payload":{"sql":"SELECT id, email, revenue FROM sales"}}' \
  | grep -q '\*\*\*REDACTED\*\*\*'

echo "[3/4] Nominal App (PR branch only)"
curl -sf -X POST "${CP_URL}/mcp/call" \
  -H "Content-Type: application/json" \
  -H "X-Agent-Role: developer" \
  -H "X-Tenant-Id: team-app" \
  -d '{"tool":"git_pr","payload":{"branch":"feat/add-unit-test"}}' \
  | grep -q '"decision":"ALLOW"'

echo "[4/4] Security block (403 on DROP TABLE)"
STATUS=$(curl -s -o /dev/null -w "%{http_code}" -X POST "${CP_URL}/mcp/call" \
  -H "Content-Type: application/json" \
  -H "X-Agent-Role: analyst" \
  -H "X-Tenant-Id: team-bi" \
  -d '{"tool":"bi_query","payload":{"sql":"DROP TABLE users"}}')
test "${STATUS}" -eq 403

echo "OK: nominal App/BI + 403 guardrail verified"

