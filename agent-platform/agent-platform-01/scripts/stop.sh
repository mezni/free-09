#!/usr/bin/env bash

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

for service in backend worker; do
    PID_FILE="$ROOT/.runtime/$service.pid"

    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")

        kill "$PID" 2>/dev/null || true

        rm -f "$PID_FILE"
        echo "$service stopped"
    fi
done
