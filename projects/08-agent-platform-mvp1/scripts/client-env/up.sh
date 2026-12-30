#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd -- "${SCRIPT_DIR}/../.." && pwd)"

ENV_FILE="${ROOT_DIR}/.env"
EXAMPLE_FILE="${ROOT_DIR}/.env.example"
COMPOSE_FILE="${ROOT_DIR}/infrastructure/docker/docker-compose.client.yml"

if [[ ! -f "${ENV_FILE}" ]]; then
    if [[ ! -f "${EXAMPLE_FILE}" ]]; then
        echo "ERROR: .env.example not found."
        exit 1
    fi

    cp "${EXAMPLE_FILE}" "${ENV_FILE}"
    echo "Created .env from .env.example."
    echo "Review .env and replace the placeholder password before continuing."
    exit 1
fi

if grep -q 'replace-with-a-local-secret' "${ENV_FILE}"; then
    echo "ERROR: Replace the placeholder POSTGRES_PASSWORD in .env."
    exit 1
fi

docker compose \
    --env-file "${ENV_FILE}" \
    -f "${COMPOSE_FILE}" \
    up -d

echo "Waiting for PostgreSQL to become healthy..."

for attempt in {1..30}; do
    STATUS="$(
        docker inspect \
            --format='{{.State.Health.Status}}' \
            insurance-demo-postgres 2>/dev/null || true
    )"

    if [[ "${STATUS}" == "healthy" ]]; then
        echo "Insurance demo environment is ready."
        exit 0
    fi

    sleep 2
done

echo "ERROR: PostgreSQL did not become healthy in time."
docker compose --env-file "${ENV_FILE}" -f "${COMPOSE_FILE}" logs postgres
exit 1
