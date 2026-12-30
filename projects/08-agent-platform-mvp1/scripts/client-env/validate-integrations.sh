
#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(git rev-parse --show-toplevel)"
CLIENT_DIR="$ROOT_DIR/environments/clients/insurance-demo"
CONFIG="$CLIENT_DIR/integrations.yaml"
ENV_FILE="$ROOT_DIR/.env"
CONTAINER="insurance-demo-postgres"

if [[ ! -f "$CONFIG" ]]; then
  echo "ERROR: Missing integrations.yaml" >&2
  exit 1
fi

if [[ ! -f "$ENV_FILE" ]]; then
  echo "ERROR: Missing root .env file" >&2
  exit 1
fi

set -a
# shellcheck disable=SC1090
source "$ENV_FILE"
set +a

: "${POSTGRES_USER:?POSTGRES_USER must be configured in .env}"
: "${POSTGRES_DB:?POSTGRES_DB must be configured in .env}"

echo "Checking local Git repositories..."

for repository in insurance-contracts insurance-bi; do
  source_path="$CLIENT_DIR/repositories/$repository"
  bare_path="$CLIENT_DIR/git/$repository.git"

  test -d "$source_path" || {
    echo "ERROR: Missing source directory: $source_path" >&2
    exit 1
  }

  test -f "$bare_path/HEAD" || {
    echo "ERROR: Missing bare Git repository: $bare_path" >&2
    exit 1
  }

  if [[ -e "$source_path/.git" ]]; then
    echo "ERROR: Nested Git repository detected: $source_path" >&2
    exit 1
  fi

  git --git-dir="$bare_path" rev-parse --verify refs/heads/main >/dev/null
  echo "OK: $repository"
done

echo "Checking documentation sources..."

for document in \
  business-glossary.md \
  insurance-domain.md \
  development-standards.md
do
  test -s "$CLIENT_DIR/documentation/$document" || {
    echo "ERROR: Missing or empty document: $document" >&2
    exit 1
  }

  echo "OK: $document"
done

echo "Checking BI repository documentation..."

BI_REPOSITORY="$CLIENT_DIR/repositories/insurance-bi"

for document in \
  README.md \
  data-dictionary.md \
  data-model.md \
  business-metrics.md
do
  test -s "$BI_REPOSITORY/$document" || {
    echo "ERROR: Missing or empty BI document: $document" >&2
    exit 1
  }

  echo "OK: $document"
done

echo "Checking PostgreSQL..."

docker exec "$CONTAINER" \
  pg_isready -U "$POSTGRES_USER" \
  -d "$POSTGRES_DB" >/dev/null

docker exec "$CONTAINER" \
  psql -v ON_ERROR_STOP=1 \
  -U "$POSTGRES_USER" \
  -d "$POSTGRES_DB" \
  -c "SELECT 1 FROM bi.v_business_kpis LIMIT 1;" >/dev/null

echo "OK: PostgreSQL and BI view"

echo "Checking integration configuration..."

uv run python - "$CONFIG" <<'PY'
import sys
from pathlib import Path
import yaml

config_path = Path(sys.argv[1])
data = yaml.safe_load(config_path.read_text())

assert data["version"] == "1.0"
assert data["tenant"]["id"] == "insurance-demo"

integrations = data["integrations"]
ids = [item["id"] for item in integrations]

assert len(ids) == len(set(ids)), "Duplicate integration IDs"

required = {
    "github-insurance-contracts",
    "github-insurance-bi",
    "insurance-postgresql",
    "insurance-documentation",
}

missing = required - set(ids)
assert not missing, f"Missing integrations: {sorted(missing)}"

for integration in integrations:
    assert integration["status"] == "enabled"
    assert integration["allowed_resources"], (
        f"Missing resource allowlist: {integration['id']}"
    )

print(f"OK: {len(integrations)} integrations declared")
PY

echo "All client integrations validated successfully."

