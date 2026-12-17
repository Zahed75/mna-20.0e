# MNA QA Report

Date: 2026-12-17

## Validation Environment

- Server: VPS `185.194.217.31` (aaPanel + Docker Compose).
- Domain: `https://mna.ovaloop.tech` (Cloudflare DNS A record).
- Odoo: `20.0+e-20260930` Enterprise, Docker image `mna-odoo-20e:latest`.
- PostgreSQL: `postgres:16-alpine`.
- Database under test: `mna_demo`.

## Checks Performed

| Check | Method | Result |
|---|---|---|
| Odoo 20 source version | `odoo/release.py` | PASS — 20.0.0 FINAL |
| Enterprise addons presence | `odoo/addons/*_enterprise` | PASS — present (licensing risk noted) |
| Module syntax (Python) | Static review + server upgrade | PASS — `mna_pos` upgraded cleanly |
| XML manifest validity | Module loading on `mna_demo` | PASS |
| Docker Compose syntax | `docker compose ps` | PASS — services healthy |
| Nginx config syntax | `nginx -t` via aaPanel | PASS — HTTPS reachable |
| HTTPS endpoint | Browser navigation | PASS — `https://mna.ovaloop.tech` loads |
| Standard ERP modules | `ir_module_module` query | PASS — accounting, sales, purchase, inventory, POS, UAE localization installed |
| MNA custom modules | `ir_module_module` query | PASS — `mna_base`, `mna_batch`, `mna_costing`, `mna_sales_sourcing`, `mna_pos` installed |
| POS product → batch selection | Browser automation | PASS — popup opens, lot selected, line shows batch |
| POS cash sale | Browser automation | PASS — order `MNA Wholesale Counter - 000002` paid, stock picking done, lot assigned |
| POS credit sale | Browser automation | PASS — order `MNA Wholesale Counter - 000003` paid with Credit method |
| POS receipt print | Browser automation | PASS — Full Receipt iframe rendered with lot, tax, total |
| Backend lot consumption | `stock_lot` query | PASS — `mna_qty_sold` increased, `mna_qty_available` decreased |
| Backend stock move lot | `stock_move_line` query | PASS — move line linked to `LP-LOC001-171226-001` |
| Backup/restore test | `scripts/backup.sh` + `scripts/restore.sh` | PASS — local backup created and restored to `mna_demo_restore`; R2 upload pending credentials |

## Known Issues

1. `mna_daybook` and `mna_uae_docs` are installed as dependency shells only; full functionality not yet implemented.
2. POS barcode scanning UI path is wired but the global `pos` object is not exposed for script-based scanning; validated via click/select workflow.
3. Off-server R2 backups cannot be configured without credentials.
4. Enterprise source is in a public repository — must be made private before production use.

## Sign-off

Demo-ready for the primary POS workflow: PO batch generation → GRN → inventory → POS batch sale → payment → receipt → stock update.
