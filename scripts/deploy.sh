#!/usr/bin/env bash
set -euo pipefail

ENV=${1:-production}
MODULES=${2:-all}
BACKUP_BEFORE_UPGRADE=${BACKUP_BEFORE_UPGRADE:-1}

echo "=== Deploying MNA Odoo: $ENV ==="

COMPOSE_FILE="docker-compose.${ENV}.yml"
if [ ! -f "$COMPOSE_FILE" ]; then
    echo "ERROR: $COMPOSE_FILE not found"
    exit 1
fi

DB_NAME=$(grep -E '^db_name' config/odoo.conf | awk -F'=' '{print $2}' | tr -d ' ')
if [ -z "$DB_NAME" ]; then
    echo "ERROR: db_name not set in config/odoo.conf"
    exit 1
fi

if [ "$BACKUP_BEFORE_UPGRADE" = "1" ]; then
    echo "--- Pre-upgrade backup ---"
    scripts/backup.sh "$ENV" "$DB_NAME"
fi

echo "--- Pulling latest code ---"
git pull origin main

echo "--- Building image ---"
docker compose -f "$COMPOSE_FILE" build

echo "--- Upgrading modules ---"
docker compose -f "$COMPOSE_FILE" run --rm odoo \
    odoo-server -c /etc/odoo/odoo.conf -d "$DB_NAME" -u "$MODULES" --stop-after-init

echo "--- Restarting Odoo ---"
docker compose -f "$COMPOSE_FILE" up -d --no-deps --force-recreate odoo

echo "--- Health check ---"
sleep 10
scripts/healthcheck.sh "$ENV"

echo "Deployment complete."
