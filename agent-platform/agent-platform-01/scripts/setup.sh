#!/usr/bin/env bash

set -e

echo "Setting up Agent Platform..."

echo "Installing backend..."
cd backend
uv sync
mkdir -p data

echo "Installing worker..."
cd ../worker
uv sync

echo "Installing MCP Gateway..."
cd ../mcp-gateway
uv sync

echo "Installing VS Code extension..."
cd ../vscode-extension
npm install
npm run compile

echo "Setup completed."
