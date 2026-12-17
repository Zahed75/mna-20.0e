#!/usr/bin/env bash
set -euo pipefail

ENV=${1:-production}
BACKUP_DIR=${2:-}
TARGET_DB=${3:-}

if [ -z "$BACKUP_DIR" ] || [ -z "$TARGET_DB" ]; then
    echo "Usage: $0 <env> <backup_dir> <target_db>"
    exit 1
fi

COMPOSE_FILE="docker-compose.${ENV}.yml"

echo "=== Restore $TARGET_DB from $BACKUP_DIR ==="

echo "--- Creating target database ---"
docker compose -f "$COMPOSE_FILE" exec -T db dropdb -U odoo --if-exists "$TARGET_DB"
docker compose -f "$COMPOSE_FILE" exec -T db createdb -U odoo "$TARGET_DB"

echo "--- Restoring database ---"
docker compose -f "$COMPOSE_FILE" exec -T db pg_restore -U odoo -d "$TARGET_DB" < "$BACKUP_DIR/db.dump"

echo "--- Restoring filestore ---"
docker compose -f "$COMPOSE_FILE" exec -T odoo mkdir -p /tmp/mna-restore
docker compose -f "$COMPOSE_FILE" cp - "$BACKUP_DIR/filestore.tar.gz" odoo:/tmp/mna-restore/filestore.tar.gz
docker compose -f "$COMPOSE_FILE" exec -T odoo tar xzf /tmp/mna-restore/filestore.tar.gz -C /var/lib/odoo/filestore/ || true

echo "Restore complete. Set db_name=$TARGET_DB in config/odoo.conf or use dbfilter to access it."
