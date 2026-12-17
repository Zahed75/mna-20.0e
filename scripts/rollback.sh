#!/usr/bin/env bash
set -euo pipefail

ENV=${1:-production}
BACKUP_DIR=${2:-}
DB_NAME=${3:-}

if [ -z "$BACKUP_DIR" ] || [ -z "$DB_NAME" ]; then
    echo "Usage: $0 <env> <backup_dir> <db_name>"
    exit 1
fi

COMPOSE_FILE="docker-compose.${ENV}.yml"

echo "=== Rolling back $ENV / $DB_NAME to $BACKUP_DIR ==="

scripts/restore.sh "$ENV" "$BACKUP_DIR" "$DB_NAME"

echo "--- Re-creating image from git revision in backup ---"
GIT_REV=$(cat "$BACKUP_DIR/git-revision.txt")
git checkout "$GIT_REV"
docker compose -f "$COMPOSE_FILE" build
docker compose -f "$COMPOSE_FILE" up -d --no-deps --force-recreate odoo

scripts/healthcheck.sh "$ENV"
echo "Rollback complete."
