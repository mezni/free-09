#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd -- "${SCRIPT_DIR}/../.." && pwd)"

ENV_FILE="${ROOT_DIR}/.env"
VERIFY_FILE="${ROOT_DIR}/environments/clients/insurance-demo/databases/bi/verify.sql"

if [[ ! -f "${ENV_FILE}" ]]; then
    echo "ERROR: .env not found."
    exit 1
fi

set -a
# shellcheck disable=SC1091
source "${ENV_FILE}"
set +a

: "${POSTGRES_USER:?POSTGRES_USER must be configured in .env}"
: "${POSTGRES_DB:?POSTGRES_DB must be configured in .env}"

docker exec -i insurance-demo-postgres \
    psql \
    -v ON_ERROR_STOP=1 \
    -U "${POSTGRES_USER}" \
    -d "${POSTGRES_DB}" \
    < "${VERIFY_FILE}"

echo
echo "BI validation successful."
