#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"

if [[ ! -f "${ROOT_DIR}/.env" ]]; then
    echo "ERROR: .env file not found."
    echo "Configure the platform environment before starting."
    exit 1
fi

docker compose \
    --env-file "${ROOT_DIR}/.env" \
    -f "${ROOT_DIR}/infrastructure/docker/docker-compose.platform.yml" \
    up -d

echo "Agent Platform infrastructure started."
