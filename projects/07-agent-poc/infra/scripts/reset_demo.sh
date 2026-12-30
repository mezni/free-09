#!/usr/bin/env bash
set -euo pipefail

docker compose down -v --remove-orphans
rm -f /tmp/poc_401.json /tmp/poc_200.json /tmp/poc_403.json /tmp/poc_409.json
find infra/git-bare -mindepth 1 ! -name '.gitkeep' -exec rm -rf {} +
echo "RESET_DEMO_OK"

