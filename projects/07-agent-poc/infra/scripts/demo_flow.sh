#!/usr/bin/env bash
set -euo pipefail

GATEWAY_URL="${MCP_GATEWAY_URL:-http://localhost:8080}"

echo "1) Default deny (expect 401)"
code_401=$(curl -s -o /tmp/poc_401.json -w "%{http_code}" \
  -X POST "${GATEWAY_URL}/mcp/call" \
  -H "Content-Type: application/json" \
  -d '{"tool":"bi_query","payload":{"sql":"SELECT id, email FROM sales"}}')
echo "-> HTTP ${code_401}"
test "${code_401}" -eq 401

echo "2) Nominal BI query with PII redaction (expect 200)"
code_200=$(curl -s -o /tmp/poc_200.json -w "%{http_code}" \
  -X POST "${GATEWAY_URL}/mcp/call" \
  -H "Content-Type: application/json" \
  -H "X-Agent-Role: analyst" \
  -H "X-Tenant-Id: team-bi" \
  -d '{"tool":"bi_query","payload":{"sql":"SELECT id, email, revenue FROM sales"}}')
echo "-> HTTP ${code_200}"
test "${code_200}" -eq 200
grep -q '\*\*\*REDACTED\*\*\*' /tmp/poc_200.json

echo "3) Destructive SQL blocked (expect 403)"
code_403=$(curl -s -o /tmp/poc_403.json -w "%{http_code}" \
  -X POST "${GATEWAY_URL}/mcp/call" \
  -H "Content-Type: application/json" \
  -H "X-Agent-Role: analyst" \
  -H "X-Tenant-Id: team-bi" \
  -d '{"tool":"bi_query","payload":{"sql":"DROP TABLE users"}}')
echo "-> HTTP ${code_403}"
test "${code_403}" -eq 403

echo "4) Anti-TOCTOU stale digest blocked (expect 409)"
code_409=$(curl -s -o /tmp/poc_409.json -w "%{http_code}" \
  -X POST "${GATEWAY_URL}/mcp/call" \
  -H "Content-Type: application/json" \
  -H "X-Agent-Role: developer" \
  -H "X-Tenant-Id: team-app" \
  -H "X-Approval-Digest: sha256:stale-digest" \
  -d '{"tool":"git_pr","payload":{"branch":"feat/tests"}}')
echo "-> HTTP ${code_409}"
test "${code_409}" -eq 409

echo "DEMO_FLOW_OK"

