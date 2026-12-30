
#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(git rev-parse --show-toplevel)"
CLIENT_DIR="$ROOT_DIR/environments/clients/insurance-demo"

if [[ -f "$ROOT_DIR/.env" ]]; then
  set -a
  # shellcheck disable=SC1091
  source "$ROOT_DIR/.env"
  set +a
fi

REPOSITORIES=(
  "insurance-contracts"
  "insurance-bi"
)

for repository in "${REPOSITORIES[@]}"; do
  source_path="$CLIENT_DIR/repositories/$repository"
  bare_path="$CLIENT_DIR/git/$repository.git"

  if [[ ! -d "$source_path" ]]; then
    echo "ERROR: Missing source directory: $source_path" >&2
    exit 1
  fi

  if [[ -e "$source_path/.git" ]]; then
    echo "ERROR: Unexpected nested Git repository: $source_path" >&2
    echo "Remove it only after confirming it contains no required history." >&2
    exit 1
  fi

  mkdir -p "$CLIENT_DIR/git"

  if [[ ! -f "$bare_path/HEAD" ]]; then
    git init --bare --initial-branch=main "$bare_path"
    echo "Created bare repository: $repository"
  else
    echo "Bare repository already exists: $repository"
  fi

  if ! git --git-dir="$bare_path" rev-parse --verify HEAD >/dev/null 2>&1; then
    git --git-dir="$bare_path" --work-tree="$source_path" add .
    git --git-dir="$bare_path" --work-tree="$source_path" \
        -c user.name="Insurance Demo" \
        -c user.email="insurance-demo@example.local" \
        commit -m "chore: initialize insurance demo repository"
  fi

  git --git-dir="$bare_path" symbolic-ref HEAD refs/heads/main
  echo "OK: $repository"
done

echo "Local Git remotes are ready."

