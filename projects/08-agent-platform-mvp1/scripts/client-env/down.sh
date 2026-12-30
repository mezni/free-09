#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd -- "${SCRIPT_DIR}/../.." && pwd)"

ENV_FILE="${ROOT_DIR}/.env"
COMPOSE_FILE="${ROOT_DIR}/infrastructure/docker/docker-compose.client.yml"

if [[ ! -f "${ENV_FILE}" ]]; then
    echo "No .env file found. Nothing to stop."
    exit 0
fi

docker compose \
    --env-file "${ENV_FILE}" \
    -f "${COMPOSE_FILE}" \
    down

echo "Insurance demo environment stopped. Data volume preserved."
