#!/usr/bin/env bash
set -euo pipefail

echo "=== MNA Odoo Production Preflight ==="
echo "Date: $(date)"

# System resources
echo "--- OS ---"
cat /etc/os-release 2>/dev/null || true
uname -a

echo "--- CPU ---"
nproc

echo "--- Memory ---"
free -h 2>/dev/null || vm_stat 2>/dev/null || true

echo "--- Disk ---"
df -h /

echo "--- Docker ---"
docker --version
docker compose version

echo "--- Running containers ---"
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" || true

echo "--- Local PostgreSQL (if any) ---"
pg_isready -h localhost 2>/dev/null || echo "No local PostgreSQL responding"

echo "--- Listening ports ---"
ss -tlnp 2>/dev/null || netstat -tlnp 2>/dev/null || true

echo "--- aaPanel ---"
if [ -d /www/server/panel ]; then
    echo "aaPanel installed"
    ls /www/server/panel/vhost/nginx/ 2>/dev/null || true
else
    echo "aaPanel not detected"
fi

echo "--- DNS resolution ---"
getent hosts mna.syscomatic.io || nslookup mna.syscomatic.io || true

echo "Preflight complete."
