#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd -- "${SCRIPT_DIR}/../.." && pwd)"

ENV_FILE="${ROOT_DIR}/.env"
BI_DIR="${ROOT_DIR}/environments/clients/insurance-demo/databases/bi"

if [[ ! -f "${ENV_FILE}" ]]; then
    echo "ERROR: .env not found. Start the client environment first."
    exit 1
fi

set -a
# shellcheck disable=SC1091
source "${ENV_FILE}"
set +a

: "${POSTGRES_USER:?POSTGRES_USER must be configured in .env}"
: "${POSTGRES_DB:?POSTGRES_DB must be configured in .env}"

CONTAINER="insurance-demo-postgres"

if ! docker inspect "${CONTAINER}" >/dev/null 2>&1; then
    echo "ERROR: PostgreSQL container is not available."
    echo "Start it with ./scripts/client-env/up.sh"
    exit 1
fi

STATUS="$(docker inspect --format='{{.State.Health.Status}}' "${CONTAINER}")"

if [[ "${STATUS}" != "healthy" ]]; then
    echo "ERROR: PostgreSQL is not healthy (status: ${STATUS})."
    exit 1
fi

apply_sql() {
    local file="$1"

    echo "Applying $(basename "${file}")..."

    docker exec -i "${CONTAINER}" \
        psql \
        -v ON_ERROR_STOP=1 \
        -U "${POSTGRES_USER}" \
        -d "${POSTGRES_DB}" \
        < "${file}"
}

apply_sql "${BI_DIR}/schema.sql"
apply_sql "${BI_DIR}/seed.sql"
apply_sql "${BI_DIR}/views.sql"

echo "Insurance BI database initialized."
