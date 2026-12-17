#!/usr/bin/env python3
"""Execute an arbitrary Odoo ORM task in the deployed container.

Usage:
    docker compose -f docker-compose.production.yml exec -T odoo \
        python3 /opt/mna-odoo-erp/scripts/odoo_orm_task.py -d mna_demo \
        "env['res.partner'].browse(25).name"
"""
import argparse
import os
import sys

sys.path.insert(0, "/opt/odoo")

import odoo
from odoo.tools import config


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-d", "--database", required=True)
    parser.add_argument("task", nargs=argparse.REMAINDER, help="Python expression using env, self, etc.")
    args = parser.parse_args()

    config["db_name"] = args.database
    config["db_host"] = os.environ.get("DB_HOST", "db")
    config["db_port"] = os.environ.get("DB_PORT", "5432")
    config["db_user"] = os.environ.get("DB_USER", "odoo")
    config["db_password"] = os.environ.get("DB_PASSWORD", "")
    config["data_dir"] = "/var/lib/odoo"

    odoo.service.server.start(preload=[args.database], stop=True)
    with odoo.api.Environment.manage():
        registry = odoo.registry(args.database)
        with registry.cursor() as cr:
            env = odoo.api.Environment(cr, odoo.SUPERUSER_ID, {})
            task_expr = " ".join(args.task)
            try:
                result = eval(task_expr, {"env": env, "odoo": odoo})
                print("RESULT:", result)
            except Exception as e:
                print("ERROR:", e)
                raise
            cr.commit()


if __name__ == "__main__":
    main()
