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

ODOO_DATA_DIR=$(grep -E '^data_dir' config/odoo.conf | awk -F'=' '{print $2}' | tr -d ' ')
FILESTORE_DIR="${ODOO_DATA_DIR}/filestore"

echo "=== Restore $TARGET_DB from $BACKUP_DIR ==="

echo "--- Creating target database ---"
docker compose -f "$COMPOSE_FILE" exec -T db dropdb -U odoo --if-exists "$TARGET_DB"
docker compose -f "$COMPOSE_FILE" exec -T db createdb -U odoo "$TARGET_DB"

echo "--- Restoring database ---"
docker compose -f "$COMPOSE_FILE" exec -T db pg_restore -U odoo -d "$TARGET_DB" < "$BACKUP_DIR/db.dump"

echo "--- Restoring filestore ---"
docker compose -f "$COMPOSE_FILE" exec -T odoo mkdir -p "$FILESTORE_DIR"
docker compose -f "$COMPOSE_FILE" cp "$BACKUP_DIR/filestore.tar.gz" "odoo:/tmp/mna-restore-filestore.tar.gz"
# The archive contains var/lib/odoo/filestore/<source_db>/... ; strip 4 levels to get <source_db>/
set +o pipefail
SOURCE_DB=$(docker compose -f "$COMPOSE_FILE" exec -T odoo tar tzf /tmp/mna-restore-filestore.tar.gz | head -1 | cut -d'/' -f5)
set -o pipefail
docker compose -f "$COMPOSE_FILE" exec -T odoo bash -c "cd $FILESTORE_DIR && rm -rf $TARGET_DB && tar xzf /tmp/mna-restore-filestore.tar.gz --strip-components=4 && mv $SOURCE_DB $TARGET_DB"

echo "Restore complete. Set db_name=$TARGET_DB in config/odoo.conf or use dbfilter to access it."
