#!/usr/bin/env bash
set -euo pipefail

ENV=${1:-production}
DB_NAME=${2:-}
MODULES=${3:-mna_base,mna_batch,mna_pos}

if [ -z "$DB_NAME" ]; then
    echo "Usage: $0 <env> <db_name> <modules>"
    exit 1
fi

COMPOSE_FILE="docker-compose.${ENV}.yml"

echo "=== Installing modules on $ENV / $DB_NAME: $MODULES ==="
docker compose -f "$COMPOSE_FILE" run --rm odoo \
    odoo-server -c /etc/odoo/odoo.conf -d "$DB_NAME" --init "$MODULES" --stop-after-init

echo "Installation complete."
