#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"

docker compose \
    --env-file "${ROOT_DIR}/.env" \
    -f "${ROOT_DIR}/infrastructure/docker/docker-compose.platform.yml" \
    down

echo "Agent Platform infrastructure stopped."
