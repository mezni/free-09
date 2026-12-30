
#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(git rev-parse --show-toplevel)"
CLIENT_DIR="$ROOT_DIR/environments/clients/insurance-demo"
SECURITY_DIR="$CLIENT_DIR/databases/bi/security"

ROLES_SQL="$SECURITY_DIR/roles.sql"
PASSWORD_SQL="$SECURITY_DIR/set-reader-password.sql"
VERIFY_SQL="$SECURITY_DIR/verify-permissions.sql"

ENV_FILE="$ROOT_DIR/.env"
CONTAINER="insurance-demo-postgres"

if [[ ! -f "$ENV_FILE" ]]; then
    echo "ERROR: Root .env file not found" >&2
    exit 1
fi

for file in "$ROLES_SQL" "$PASSWORD_SQL" "$VERIFY_SQL"; do
    if [[ ! -s "$file" ]]; then
        echo "ERROR: Missing or empty SQL file: $file" >&2
        exit 1
    fi
done

set -a
# shellcheck disable=SC1090
source "$ENV_FILE"
set +a

: "${POSTGRES_USER:?POSTGRES_USER is required}"
: "${POSTGRES_DB:?POSTGRES_DB is required}"
: "${BI_DB_PASSWORD:?BI_DB_PASSWORD is required}"

if ! docker inspect "$CONTAINER" >/dev/null 2>&1; then
    echo "ERROR: PostgreSQL container does not exist" >&2
    exit 1
fi

if [[ "$(docker inspect -f '{{.State.Running}}' "$CONTAINER")" != "true" ]]; then
    echo "ERROR: PostgreSQL container is not running" >&2
    exit 1
fi

echo "Applying BI reader role configuration..."

docker exec -i "$CONTAINER" \
    psql -v ON_ERROR_STOP=1 \
    -U "$POSTGRES_USER" \
    -d "$POSTGRES_DB" \
    < "$ROLES_SQL"

echo "Setting BI reader password..."

docker exec -i "$CONTAINER" \
    psql -v ON_ERROR_STOP=1 \
    -v "bi_password=$BI_DB_PASSWORD" \
    -U "$POSTGRES_USER" \
    -d "$POSTGRES_DB" \
    < "$PASSWORD_SQL"

echo "Verifying database permissions..."

docker exec -i "$CONTAINER" \
    psql -v ON_ERROR_STOP=1 \
    -U "$POSTGRES_USER" \
    -d "$POSTGRES_DB" \
    < "$VERIFY_SQL"

echo "BI reader security configuration applied successfully."

