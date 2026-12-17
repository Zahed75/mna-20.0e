#!/usr/bin/env bash
set -euo pipefail

ENV=${1:-production}
DB_NAME=${2:-mna_demo}
INIT_MODULES=${3:-base}

echo "=== Bootstrapping MNA Odoo environment: $ENV / DB: $DB_NAME ==="

COMPOSE_FILE="docker-compose.${ENV}.yml"
if [ ! -f "$COMPOSE_FILE" ]; then
    echo "ERROR: $COMPOSE_FILE not found"
    exit 1
fi

if [ ! -f config/odoo.conf ]; then
    echo "Creating config/odoo.conf from template..."
    cp config/odoo.conf.template config/odoo.conf
    echo "EDIT config/odoo.conf with real secrets before running again."
    exit 1
fi

echo "--- Building image ---"
docker compose -f "$COMPOSE_FILE" build

echo "--- Starting database ---"
docker compose -f "$COMPOSE_FILE" up -d db
sleep 5

echo "--- Creating database and initializing modules ---"
docker compose -f "$COMPOSE_FILE" run --rm odoo \
    odoo-server -c /etc/odoo/odoo.conf -d "$DB_NAME" --init "$INIT_MODULES" --stop-after-init

echo "--- Starting Odoo ---"
docker compose -f "$COMPOSE_FILE" up -d

echo "Bootstrap complete. Health check:"
scripts/healthcheck.sh "$ENV"
