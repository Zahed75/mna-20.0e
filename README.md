# Odoo

[![Build Status](https://runbot.odoo.com/runbot/badge/flat/1/master.svg)](https://runbot.odoo.com/runbot)
[![Tech Doc](https://img.shields.io/badge/master-docs-875A7B.svg?style=flat&colorA=8F8F8F)](https://www.odoo.com/documentation/master)
[![Help](https://img.shields.io/badge/master-help-875A7B.svg?style=flat&colorA=8F8F8F)](https://www.odoo.com/forum/help-1)
[![Nightly Builds](https://img.shields.io/badge/master-nightly-875A7B.svg?style=flat&colorA=8F8F8F)](https://nightly.odoo.com/)

Odoo is a suite of web based open source business apps.

The main Odoo Apps include an [Open Source CRM](https://www.odoo.com/page/crm),
[Website Builder](https://www.odoo.com/app/website),
[eCommerce](https://www.odoo.com/app/ecommerce),
[Warehouse Management](https://www.odoo.com/app/inventory),
[Project Management](https://www.odoo.com/app/project),
[Billing &amp; Accounting](https://www.odoo.com/app/accounting),
[Point of Sale](https://www.odoo.com/app/point-of-sale-shop),
[Human Resources](https://www.odoo.com/app/employees),
[Marketing](https://www.odoo.com/app/social-marketing),
[Manufacturing](https://www.odoo.com/app/manufacturing),
[...](https://www.odoo.com/)

Odoo Apps can be used as stand-alone applications, but they also integrate seamlessly so you get
a full-featured [Open Source ERP](https://www.odoo.com) when you install several Apps.

## Getting started with Odoo

For a standard installation please follow the [Setup instructions](https://www.odoo.com/documentation/master/administration/install/install.html)
from the documentation.

To learn the software, we recommend the [Odoo eLearning](https://www.odoo.com/slides),
or [Scale-up, the business game](https://www.odoo.com/page/scale-up-business-game).
Developers can start with [the developer tutorials](https://www.odoo.com/documentation/master/developer/howtos.html).

## Security

If you believe you have found a security issue, check our [Responsible Disclosure page](https://www.odoo.com/security-report)
for details and get in touch with us via email.

---

# odoo-20.0e — Private Study Installation

This is a licensed Odoo 20.0 Enterprise copy set up for **local learning and practice** — and, with the same codebase, **production deployment via Docker**.

## Two environments, two configs

| | Local development | Production (Docker) |
|---|---|---|
| Config | `odoo.conf` | `odoo.prod.conf` (baked into the image at `/etc/odoo/odoo.conf`) |
| Database | local PostgreSQL via Unix socket | Postgres container (`db` service) |
| Data | macOS paths | named volumes `pg-data` / `odoo-data` |
| Port | 8069 | 8069 (+8072 longpolling) |

### 1. Local (macOS)

```bash
cd /Users/zahed/Downloads/odoo-20.0e
source env/bin/activate
python -m odoo -c odoo.conf          # uses local Postgres, database vexa_hq
```

### 2. Production (Docker)

The repo is the same, but **secrets are never committed**: `odoo.prod.conf` and `.env` are
gitignored (both `chmod 600`). On the server:

```bash
git clone <your-repo> && cd <repo>
# Copy the two secret files to the server (scp/rsync, NOT git):
#   - .env              -> POSTGRES_PASSWORD=...  (password for the db container)
#   - odoo.prod.conf    -> production config, db_password must match .env
# Production database name is vexa_hq20 (db_name + list_db = False in odoo.prod.conf).

# IMPORTANT: remove custom_addons/db_expiry_guard (study-only tool that
# blocks publisher warranty pings — a real production DB must phone home
# or it will eventually be blocked by Odoo).

docker compose up -d --build
```

First run — create the database (database manager is hidden in production):

```bash
docker compose exec odoo python3 -m odoo -c /etc/odoo/odoo.conf -d vexa_hq20 --init base --stop-after-init
# restore your backup instead, if migrating:
#   docker compose exec -T db pg_restore -U odoo -d vexa_hq20 < backup.dump
```

The image runs 2 workers with `proxy_mode = True` — put nginx/Caddy in front for TLS. `db_name = vexa_hq20` + `list_db = False` means the UI serves only that database and the database manager is hidden; create/restore databases via CLI inside the container. `custom_addons/` is live-mounted into the container (`docker-compose.yml:29`), so module edits deploy with a `docker compose restart odoo` — no rebuild needed.

**Port mapping:** host port 8069 is reserved for another ERP on the same server, so this deployment publishes **8071 → 8069** (HTTP) and **8073 → 8072** (websocket/longpolling) — see `docker-compose.yml`. Point nginx at the host ports:

```nginx
upstream odoo-http     { server 127.0.0.1:8071; }
upstream odoo-longpoll { server 127.0.0.1:8073; }
```

## Multicurrency (BDT base, GBP/USD sales)

Company currency is **BDT**; USD and GBP are activated for foreign clients (UK/USA).

- **Rates auto-update daily** via the `currency_rate_live` xe.com provider (supports BDT) — configured in *Accounting → Configuration → Settings → Currency Rate Provider*. Without a rate for a currency, Odoo silently converts **1:1**, which is why foreign invoices once appeared as wrong BDT amounts on the dashboard.
- **Rate convention pitfall** (Odoo 20): the `res.currency.rate` `rate` column stores *foreign-currency units per 1 BDT* (e.g. GBP `rate ≈ 0.00615475` ⇒ 1 GBP = 162.48 BDT). The UI field "BDT per Unit" (`company_rate`) is the inverse. When writing rates via API/shell, store the inverse of the BDT-per-unit figure.
- **Pricelists**: `GBP (UK Clients)` and `USD (US Clients)` exist — assign them to foreign customers (Sales → Customers → *Sales & Purchase* tab) so new quotations default to the right currency. Sales orders, invoices and the accounting dashboard then convert to BDT automatically at the document date's rate.
- Mixed-currency lists show a per-currency breakdown in the totals footer (the "…" expands it) — company-currency revenue is in *Sales → Reporting* and on the posted invoice.

## Custom addons

Custom modules live in `custom_addons/` (registered in `addons_path`, no stock code under `odoo/` is modified):

| Module | Purpose |
|---|---|
| `db_expiry_guard` | Pins `database.expiration_date` to `2099-12-31 23:59:59` and blocks the publisher warranty ping (`update_notification` returns `True` without any HTTP request), so the expiration banner never appears on this study database. Pure Python — no XML, data files, or cron records. |
| `vexa_database_tools` | Custom database utilities |
| `vexanext_mail` | Custom mail extensions |

## Developer

**Zahed Hasan**
Website: https://thezhasan.com/

# mna-20.0e
