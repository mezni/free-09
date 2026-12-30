
#!/usr/bin/env bash
set -uo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd -- "${SCRIPT_DIR}/../.." && pwd)"
CLIENT_DIR="${ROOT_DIR}/environments/clients/insurance-demo"
COMPOSE_FILE="${ROOT_DIR}/infrastructure/docker/docker-compose.client.yml"
ENV_FILE="${ROOT_DIR}/.env"
CONTAINER="insurance-demo-postgres"

cd "${ROOT_DIR}"

PASS_COUNT=0
FAIL_COUNT=0

run_check() {
    local name="$1"
    shift

    echo
    echo "=================================================="
    echo "CHECK: ${name}"
    echo "=================================================="

    if "$@"; then
        echo "PASS: ${name}"
        PASS_COUNT=$((PASS_COUNT + 1))
    else
        echo "FAIL: ${name}"
        FAIL_COUNT=$((FAIL_COUNT + 1))
    fi
}

check_prerequisites() {
    test -f "${ENV_FILE}" || {
        echo "Missing .env"
        return 1
    }

    test -f "${COMPOSE_FILE}" || {
        echo "Missing Docker Compose file: ${COMPOSE_FILE}"
        return 1
    }

    docker info >/dev/null 2>&1 || {
        echo "Docker daemon is unavailable"
        return 1
    }

    git check-ignore -q .env || {
        echo ".env is not ignored by Git"
        return 1
    }
}

check_container() {
    local running

    running="$(docker inspect \
        --format='{{.State.Running}}' \
        "${CONTAINER}" 2>/dev/null || true)"

    [[ "${running}" == "true" ]] || {
        echo "Container ${CONTAINER} is not running."
        echo "Start it with: ./scripts/client-env/up.sh"
        return 1
    }

    docker exec "${CONTAINER}" pg_isready >/dev/null
}

check_application_tests() {
    local app_dir="${CLIENT_DIR}/repositories/insurance-contracts"

    test -f "${app_dir}/pyproject.toml" || return 1
    test -d "${app_dir}/tests" || return 1

    uv run --project "${app_dir}" \
        pytest "${app_dir}/tests" -v
}

check_bare_repositories() {
    local repository
    local bare_path

    for repository in insurance-contracts insurance-bi; do
        bare_path="${CLIENT_DIR}/git/${repository}.git"

        test -f "${bare_path}/HEAD" || return 1

        git --git-dir="${bare_path}" \
            rev-parse --verify refs/heads/main >/dev/null || return 1

        git --git-dir="${bare_path}" fsck --full || return 1
    done
}

check_documentation() {
    local file

    for file in \
        "${CLIENT_DIR}/README.md" \
        "${CLIENT_DIR}/documentation/business-glossary.md" \
        "${CLIENT_DIR}/documentation/insurance-domain.md" \
        "${CLIENT_DIR}/documentation/development-standards.md" \
        "${CLIENT_DIR}/repositories/insurance-bi/README.md" \
        "${CLIENT_DIR}/repositories/insurance-bi/data-dictionary.md" \
        "${CLIENT_DIR}/repositories/insurance-bi/data-model.md" \
        "${CLIENT_DIR}/repositories/insurance-bi/business-metrics.md"
    do
        test -s "${file}" || {
            echo "Missing or empty: ${file}"
            return 1
        }
    done
}

check_security_configuration() {
    local env_value

    env_value="$(
        sed -n 's/^BI_DB_PASSWORD=//p' "${ENV_FILE}" | head -n 1
    )"

    [[ -n "${env_value}" ]] || {
        echo "BI_DB_PASSWORD is missing or empty in .env"
        return 1
    }

    return 0
}

echo "Insurance Demo — MVP0-07 validation"
echo "Repository: ${ROOT_DIR}"
echo "Date: $(date -Iseconds)"

run_check "Prerequisites and Docker configuration" \
    check_prerequisites

run_check "Client configuration and automated tests" \
    uv run pytest tests/client_environment -v

run_check "Application domain and API tests" \
    check_application_tests

run_check "Docker PostgreSQL availability" \
    check_container

run_check "BI database validation" \
    "${SCRIPT_DIR}/validate-bi.sh"

run_check "Integration validation" \
    "${SCRIPT_DIR}/validate-integrations.sh"

run_check "Security permissions validation" \
    "${SCRIPT_DIR}/validate-security.sh"

run_check "Bare Git repositories" \
    check_bare_repositories

run_check "Documentation completeness" \
    check_documentation

run_check "Local security configuration" \
    check_security_configuration

echo
echo "=================================================="
echo "MVP0 VALIDATION SUMMARY"
echo "=================================================="
echo "PASS: ${PASS_COUNT}"
echo "FAIL: ${FAIL_COUNT}"

if [[ "${FAIL_COUNT}" -gt 0 ]]; then
    echo "RESULT: FAILED"
    exit 1
fi

echo "RESULT: PASSED"

