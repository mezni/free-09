#!/usr/bin/env bash

set -e

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "Checking backend..."
cd "$ROOT/backend"
uv run ruff check .
uv run pytest -v

echo "Checking worker..."
cd "$ROOT/worker"
uv run pytest -v

echo "Checking VS Code extension..."
cd "$ROOT/vscode-extension"
npm run compile

echo "All checks passed."
