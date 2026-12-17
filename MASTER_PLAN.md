# MNA Odoo 20 Enterprise — Master Plan

## Objective
Implement, configure, customize, test, and deploy the MNA wholesale/distribution ERP on Odoo 20 Enterprise with a working procurement → batch → inventory → POS demonstration by 2026-12-18.

## Phase P0 — Infrastructure (B00–B01)

1. Verify Odoo 20.0 source (Community + Enterprise addons present).
2. Inspect VPS / aaPanel (blocked: SSH unreachable from this environment).
3. Build Dockerfile and Docker Compose production stack.
4. Configure aaPanel Nginx reverse proxy and SSL (template prepared; needs VPS access).
5. Create separate `mna_production`, `mna_demo`, `mna_staging` database targets.
6. Implement backup/restore/healthcheck scripts.

## Phase P1 — Standard ERP (B02)

1. Install standard modules: Accounting, Sales, Purchase, Inventory, Barcode, POS, Contacts, Project, Analytic, Documents, Sign, Approvals, Employees, Attendances, UAE localization (`l10n_ae`), Landed Costs, Dropshipping.
2. Configure UAE company, AED currency, Asia/Dubai timezone, warehouses, UoMs, products, taxes, journals, payment terms, user roles.

## Phase P2 — Custom Addons (B03–B07 prioritized for demo)

| Module | Purpose | Priority |
|---|---|---|
| `mna_base` | Security groups, KYC, partner controls, cancellation/audit logs | P0 (needed by all) |
| `mna_batch` | PO-driven lot/batch generation, GRN, rejected stock, barcode labels | P0 (core demo flow) |
| `mna_costing` | Landed cost allocation, batch ledger, batch P&L | P1 (post-demo) |
| `mna_sales_sourcing` | Mixed fulfilment, dropship acceptance, credit exposure | P1 (post-demo) |
| `mna_pos` | Batch-first POS, stock validation, credit control, receipts | P0 (demo critical) |
| `mna_daybook` | Daily book, customer consumption | P2 |
| `mna_uae_docs` | Trade license, VAT, signed docs, tax invoice | P2 |

## Phase P3 — Reporting & Accounting (B10–B11)

1. Configure Chart of Accounts, partner ledger, AR/AP, aging, VAT reports.
2. Implement project-wise analytic accounting.
3. Build batch profitability and daily book reports.

## Phase P4 — Migration & Go-live (B12–B14)

1. Create migration templates for customers, suppliers, products, lots, opening inventory, TB, AR/AP.
2. Build dry-run validation and reconciliation reports.
3. Obtain MNA finance approval before activating live financial operations.

## Demo Flow (B08)

Purchase Order → Automatic Batch Generation → Goods Receipt → Batch Barcode → Inventory Availability → POS Batch Scan → Customer Selection → Payment → Receipt/Invoice → Stock Update → Accounting → Batch Profitability.

## Current Blockers

- SSH access to `mna.syscomatic.io` unavailable from this environment.
- Docker daemon not available on local macOS.
- Python 3.15.2 installed locally is outside Odoo 20 supported range (3.12–3.14).
- Enterprise source present in public GitHub repository (licensing risk).
