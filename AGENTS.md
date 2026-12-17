# MNA Odoo ERP — Agent Instructions

## Project context

Odoo 20.0 Enterprise implementation for MNA wholesale/distribution.
Custom addons live under `custom_addons/` and must use the `mna_` prefix.
Never modify `odoo/` core or original Enterprise addons.

## Module dependency graph

```
mna_base
    └── mna_batch
          └── mna_costing
                └── mna_sales_sourcing
                      ├── mna_pos
                      └── mna_daybook
mna_uae_docs
```

## Conventions

- Python: match Odoo 20 source style; use ORM, no direct SQL for business logic.
- Models: extend via `_inherit`; create new models only when necessary.
- Security: always define `ir.model.access.csv` and record rules for company isolation.
- No hardcoded IDs, account codes, tax IDs, warehouse IDs, or credentials.
- Use `mna_` prefix for all new technical names.
- XML views: inherit from standard views where possible.
- Tests: add Odoo `TransactionCase`/`HttpCase` tests for every non-trivial feature.

## Critical blockers

- SSH to `mna.syscomatic.io` is currently unreachable from this environment.
- Docker daemon is not available locally.
- Python 3.15.2 is installed locally; Odoo 20 supports 3.12–3.14.

## What to preserve

- `odoo/` source untouched.
- Enterprise licensing respected: do not publish Enterprise source.
- `db_expiry_guard` must be removed before licensed production deployment.

## Demo priority

For the 2026-12-18 demo, prioritize:
1. `mna_base` (security, KYC, cancellation)
2. `mna_batch` (PO → lot generation → GRN → barcode)
3. `mna_pos` (batch scan, stock validation, payment, receipt)
4. `scripts/seed_demo.py` and `docs/DEMO_GUIDE.md`
