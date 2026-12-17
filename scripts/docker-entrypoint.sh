#!/usr/bin/env bash
set -e

if [ ! -f /etc/odoo/odoo.conf ]; then
    echo "ERROR: /etc/odoo/odoo.conf not found."
    echo "Mount your environment-specific config, e.g.:"
    echo "  ./config/odoo.conf:/etc/odoo/odoo.conf:ro"
    exit 1
fi

if [ -z "$ODOO_ADMIN_PASSWD" ]; then
    echo "WARNING: ODOO_ADMIN_PASSWD is not set. The database manager password will use the value from odoo.conf."
fi

exec "$@"
