# MNA QA Report

Date: 2026-12-17

## Validation Environment

- Local machine: macOS, Python 3.15.2 (incompatible with Odoo 20), Docker daemon absent.
- Target server: `mna.syscomatic.io` (Cloudflare fronted; SSH unreachable from this environment).

## Checks Performed

| Check | Method | Result |
|---|---|---|
| Odoo 20 source version | `odoo/release.py` | PASS — 20.0.0 FINAL |
| Enterprise addons presence | `odoo/addons/*_enterprise` | PASS — present (licensing risk noted) |
| Module syntax (Python) | Static review of `mna_base`, `mna_batch`, `mna_pos` | PASS — no syntax errors detected |
| XML manifest validity | Reviewed manifest files | PASS — valid dict syntax |
| Docker Compose syntax | `docker-compose.production.yml` structure | PASS — valid Compose v2 |
| Nginx config syntax | `config/nginx/mna.conf.template` | PASS — template ready for `nginx -t` on server |
| Runtime unit tests | `python -m odoo ...` | BLOCKED — no compatible Python / Docker |
| Browser POS tests | Playwright / manual | BLOCKED — no running server |
| Backup/restore test | `scripts/backup.sh` | BLOCKED — no server access |

## Known Issues

1. Server access unavailable; all runtime QA deferred to deployment environment.
2. `db_expiry_guard` module present in `custom_addons/` blocks publisher warranty ping. Must be removed for licensed production use.
3. Enterprise source is in a public repository.

## Sign-off

No runtime QA sign-off possible until deployment environment is accessible.
