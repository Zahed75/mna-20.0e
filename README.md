# MNA Odoo 20 Enterprise ERP

Wholesale and distribution ERP implementation for MNA on Odoo 20.0 Enterprise.

## Status

- **Date**: 2026-12-17
- **Odoo version**: 20.0.0 FINAL (Enterprise)
- **Current phase**: B01/B03–B07 infrastructure and core custom modules drafted
- **Demo target**: 2026-12-18

## Quick start (production Docker)

```bash
cp .env.example .env          # fill secrets
mkdir -p config
cp config/odoo.conf.template config/odoo.conf  # fill secrets

docker compose -f docker-compose.production.yml up -d --build

# Create demo database and install MNA modules
scripts/bootstrap.sh production mna_demo base
scripts/install_modules.sh production mna_demo mna_base,mna_batch,mna_pos

# Seed demo data
docker compose -f docker-compose.production.yml exec odoo \
    python3 scripts/seed_demo.py -d mna_demo
```

## Custom addons

| Module | Purpose | Status |
|---|---|---|
| `mna_base` | Security, KYC, partner controls, cancellation/audit logs | Implemented |
| `mna_batch` | PO-driven batch/lot generation, GRN, barcode labels | Implemented |
| `mna_costing` | Landed cost allocation, batch ledger | Shell |
| `mna_sales_sourcing` | Mixed fulfilment, dropship, credit override | Shell + credit override |
| `mna_pos` | Batch-first POS, stock validation, receipts | Implemented |
| `mna_daybook` | Daily book, customer consumption | Shell |
| `mna_uae_docs` | UAE trade license, VAT, signed docs | Shell |

## Important notices

- **Enterprise source licensing**: Enterprise addons are present in `odoo/addons/`. The remote repository is currently public. Make the repository private or remove Enterprise source before any public release.
- **Server access**: SSH to `mna.syscomatic.io` is unreachable from this development environment. Deployment and runtime verification require restored access.
- **Local runtime**: This macOS environment has Python 3.15.2 (outside Odoo 20 supported range) and no Docker daemon. Local Odoo execution is not possible; use the Docker stack on the VPS.
- **Study module removed in Docker image**: `custom_addons/db_expiry_guard` is excluded from the Docker image build because it blocks the publisher warranty ping required for licensed production use.

## Documentation

- `docs/REQUIREMENTS_MATRIX.md`
- `docs/DESIGN_DECISIONS.md`
- `docs/DEMO_GUIDE.md`
- `docs/QA_REPORT.md`
- `MASTER_PLAN.md`
- `PROGRESS.md`
