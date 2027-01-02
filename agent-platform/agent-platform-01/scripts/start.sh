#!/usr/bin/env bash

set -e

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "Starting Agent Platform..."

cd "$ROOT/backend"
uv run uvicorn api.main:app \
    --host 127.0.0.1 \
    --port 8000 &

BACKEND_PID=$!

cd "$ROOT/worker"
uv run python -m worker.main &

WORKER_PID=$!

mkdir -p "$ROOT/.runtime"

echo "$BACKEND_PID" > "$ROOT/.runtime/backend.pid"
echo "$WORKER_PID" > "$ROOT/.runtime/worker.pid"

echo "Backend PID: $BACKEND_PID"
echo "Worker PID: $WORKER_PID"

wait
