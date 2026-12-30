#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd -- "${SCRIPT_DIR}/../.." && pwd)"

ENV_FILE="${ROOT_DIR}/.env"
COMPOSE_FILE="${ROOT_DIR}/infrastructure/docker/docker-compose.client.yml"

if [[ ! -f "${ENV_FILE}" ]]; then
    echo "ERROR: .env not found. Run up.sh first."
    exit 1
fi

echo "WARNING: This will permanently delete the insurance demo database volume."
read -r -p "Type 'reset' to continue: " CONFIRMATION

if [[ "${CONFIRMATION}" != "reset" ]]; then
    echo "Reset cancelled."
    exit 0
fi

docker compose \
    --env-file "${ENV_FILE}" \
    -f "${COMPOSE_FILE}" \
    down --volumes

echo "Database volume removed."
echo "Run scripts/client-env/up.sh to recreate the environment."
