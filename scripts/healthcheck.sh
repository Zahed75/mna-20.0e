#!/usr/bin/env bash
set -euo pipefail

ENV=${1:-production}
COMPOSE_FILE="docker-compose.${ENV}.yml"

echo "=== Healthcheck: $ENV ==="

echo "--- Container status ---"
docker compose -f "$COMPOSE_FILE" ps

echo "--- HTTP health endpoint ---"
HTTP_PORT=${ODOO_HTTP_PORT:-8071}
curl -fsS http://127.0.0.1:${HTTP_PORT}/web/health >/dev/null && echo "HTTP OK" || echo "HTTP FAIL"

echo "--- Database connectivity ---"
docker compose -f "$COMPOSE_FILE" exec -T db pg_isready -U odoo || true

echo "Healthcheck complete."
