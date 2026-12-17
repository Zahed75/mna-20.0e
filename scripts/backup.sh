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
# The Odoo config data_dir is the authoritative root; filestore lives directly under it.
ODOO_DATA_DIR=$(grep -E '^data_dir' config/odoo.conf | awk -F'=' '{print $2}' | tr -d ' ')
FILESTORE_PATH="${ODOO_DATA_DIR}/filestore/${DB_NAME}"
docker compose -f "$COMPOSE_FILE" exec -T odoo tar czf - "$FILESTORE_PATH" > "$BACKUP_DIR/filestore.tar.gz" || {
    echo "WARNING: filestore archive failed for $FILESTORE_PATH"
}

echo "--- Config and version ---"
cp config/odoo.conf "$BACKUP_DIR/odoo.conf.sanitized"
(git rev-parse HEAD > "$BACKUP_DIR/git-revision.txt" 2>/dev/null) || echo "unknown" > "$BACKUP_DIR/git-revision.txt"
docker compose -f "$COMPOSE_FILE" exec -T odoo odoo-server --version > "$BACKUP_DIR/odoo-version.txt" || true

echo "--- Checksum ---"
(cd "$BACKUP_DIR" && sha256sum db.dump filestore.tar.gz > checksums.sha256)

echo "Backup complete: $BACKUP_DIR"

# Optional R2 upload (requires credentials and awscli/boto3 on the host)
if [ -n "${R2_ENDPOINT_URL:-}" ] && [ -n "${R2_ACCESS_KEY_ID:-}" ] && [ -n "${R2_SECRET_ACCESS_KEY:-}" ] && [ -n "${R2_BUCKET_NAME:-}" ]; then
    echo "--- R2 credentials present; run scripts/backup_r2.py to upload ---"
fi
