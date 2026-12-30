
#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(git rev-parse --show-toplevel)"
CLIENT_DIR="$ROOT_DIR/environments/clients/insurance-demo"

ENV_FILE="$ROOT_DIR/.env"
CONTAINER="insurance-demo-postgres"

set -a
# shellcheck disable=SC1090
source "$ENV_FILE"
set +a

: "${POSTGRES_USER:?POSTGRES_USER is required}"
: "${POSTGRES_DB:?POSTGRES_DB is required}"

echo "Checking role configuration..."

docker exec -i "$CONTAINER" \
  psql -v ON_ERROR_STOP=1 \
  -U "$POSTGRES_USER" \
  -d "$POSTGRES_DB" \
  -f /dev/stdin \
  < "$CLIENT_DIR/databases/bi/security/verify-permissions.sql"

echo "Checking approved view access..."

docker exec "$CONTAINER" \
  psql -v ON_ERROR_STOP=1 \
  -U "$POSTGRES_USER" \
  -d "$POSTGRES_DB" \
  -c "SET ROLE insurance_bi_reader; SELECT * FROM bi.v_business_kpis;"

echo "Checking forbidden table access..."

if docker exec "$CONTAINER" \
  psql -v ON_ERROR_STOP=1 \
  -U "$POSTGRES_USER" \
  -d "$POSTGRES_DB" \
  -c "SET ROLE insurance_bi_reader; SELECT * FROM bi.customer;" \
  >/dev/null 2>&1
then
  echo "ERROR: BI reader unexpectedly accessed bi.customer" >&2
  exit 1
fi

echo "PASS: Direct customer table access denied"

if docker exec "$CONTAINER" \
  psql -v ON_ERROR_STOP=1 \
  -U "$POSTGRES_USER" \
  -d "$POSTGRES_DB" \
  -c "SET ROLE insurance_bi_reader; SELECT * FROM bi.insurance_contract;" \
  >/dev/null 2>&1
then
  echo "ERROR: BI reader unexpectedly accessed bi.insurance_contract" >&2
  exit 1
fi

echo "PASS: Direct contract table access denied"

echo "All PostgreSQL security checks passed."

