#!/usr/bin/env bash
set -euo pipefail

ENV=${1:-production}
DB_NAME=${2:-}
COMPOSE_FILE="docker-compose.${ENV}.yml"

if [ -z "$DB_NAME" ]; then
    DB_NAME=$(grep -E '^db_name' config/odoo.conf | awk -F'=' '{print $2}' | tr -d ' ')
fi

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR=${BACKUP_DEST:-./backups}/${ENV}/${TIMESTAMP}
mkdir -p "$BACKUP_DIR"

echo "=== Backup $ENV / $DB_NAME to $BACKUP_DIR ==="

echo "--- Database dump ---"
docker compose -f "$COMPOSE_FILE" exec -T db pg_dump -U odoo -Fc "$DB_NAME" > "$BACKUP_DIR/db.dump"

echo "--- Filestore ---"
ODOO_DATA_DIR=$(docker compose -f "$COMPOSE_FILE" exec -T odoo python3 -c "import odoo.tools.config; print(odoo.tools.config['data_dir'])")
docker compose -f "$COMPOSE_FILE" exec -T odoo tar czf - "${ODOO_DATA_DIR}/filestore/${DB_NAME}" > "$BACKUP_DIR/filestore.tar.gz" || true

echo "--- Config and version ---"
cp config/odoo.conf "$BACKUP_DIR/odoo.conf.sanitized"
git rev-parse HEAD > "$BACKUP_DIR/git-revision.txt"
docker compose -f "$COMPOSE_FILE" exec -T odoo odoo-server --version > "$BACKUP_DIR/odoo-version.txt" || true

echo "Backup complete: $BACKUP_DIR"
