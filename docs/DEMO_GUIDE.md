# MNA Client Demonstration Guide

Date: 2026-12-18 (scheduled)
Target: 15–20 minute live walkthrough

## URLs

- Production (not for demo transactions): `https://mna.ovaloop.tech`
- Demo environment: `https://mna.ovaloop.tech?db=mna_demo`

Demo credentials are stored outside this repository.

## Required Users

| Role | Purpose |
|---|---|
| Administrator | Module setup, company configuration, viewing audit logs |
| POS User / Cashier | Runs the POS sale workflow |
| Sales Manager | Approves credit override if shown |

## Preparation (run before the demo)

1. Ensure the demo database `mna_demo` exists and is isolated from `mna_production`.
2. Build and start the stack:
   ```bash
   cd /opt/mna-odoo-erp
   docker compose -f docker-compose.production.yml up -d --build
   ```
3. Install/upgrade MNA modules on `mna_demo`:
   ```bash
   docker compose -f docker-compose.production.yml exec odoo \
       odoo-server -c /etc/odoo/odoo.conf -u mna_pos -d mna_demo --stop-after-init --no-http
   ```
4. Seed demo data (idempotent; safe to re-run only on `mna_demo`):
   ```bash
   docker compose -f docker-compose.production.yml exec odoo \
       python3 /opt/mna-odoo-erp/scripts/seed_demo.py -d mna_demo
   ```
5. Open a POS session for the demo shop **MNA Wholesale Counter**.
6. Print a few batch barcode labels from **Inventory → Lots/Serial Numbers**.

## Demonstration Flow

### 1. Purchase Order → Automatic Batch Generation

- Navigate to **Purchase → Orders → Purchase Orders**.
- Open `PO-LOCAL-DEMO` (Local Fresh Produce LLC).
- Confirm the PO.
- Show the generated batch number on the PO line, e.g. `LP-LOC001-171226-001`.
- Open the second PO `PO-IMPORT-DEMO` and confirm to show import batch format `IP-IMP001-171226-001`.

### 2. Goods Receipt (GRN)

- Open the incoming shipment for the local PO.
- Show batch/lot prefilled on receipt lines.
- Validate the receipt.
- Navigate to **Inventory → Lots/Serial Numbers** and show:
  - Received quantity
  - Accepted quantity
  - Available quantity

### 3. Batch Barcode Label

- From the lot form, click **Print Label**.
- Show the Code128 barcode, batch number, product, vendor, date, and quantity.

### 4. POS Batch Scan/Select Sale

- Open **Point of Sale** and start a session for **MNA Wholesale Counter**.
- Select customer **Green Mart Wholesale**.
- Click product **Fresh Tomatoes** (or scan batch barcode `LP-LOC001-171226-001`).
- The **Select Batch** popup opens; choose `LP-LOC001-171226-001`.
- The order line shows:
  - Valid product lot icon
  - Batch reference and available quantity
- Select payment method **Cash** and validate.
- Click **Print → Full Receipt** to show the ticket with lot number, tax, and total.

### 5. Negative Validation Scenarios

- Try to proceed to payment for a lot-tracked product without selecting a batch → blocked by lot validation.
- Try quantity greater than available → backend validation blocks the order.
- Select **Small Café (Restricted Credit)** and attempt a **Credit** sale that exceeds the available credit (AED 100 limit minus existing exposure) → blocked.
- Show manager credit override flow (if configured).

### 6. Stock Update and Accounting

- Return to **Inventory → Lots/Serial Numbers**.
- Show sold quantity increased and available quantity decreased for `LP-LOC001-171226-001`.
- Open **Point of Sale → Orders** and show the paid order.
- POS session closing will post the accounting entries.

### 7. Batch Profitability (analytical only)

- Open the batch form and summarize purchase cost vs. revenue.
- Full batch P&L and landed-cost allocation are implemented in `mna_costing` for post-demo.

## Expected Demo References

| Item | Reference |
|---|---|
| Local supplier | Local Fresh Produce LLC (`LOC001`) |
| Import supplier | Global Produce Imports (`IMP001`) |
| Approved customer | Green Mart Wholesale |
| Restricted customer | Small Café (Restricted Credit) |
| Demo products | Fresh Tomatoes, Potatoes, Red Onions, Green Apples, Bananas, Oranges, Cucumbers, Carrots |
| Local batch example | `LP-LOC001-171226-001` |
| Import batch example | `IP-IMP001-171226-001` |

## Known Limitations for the Demo

- `mna_daybook` and `mna_uae_docs` are installed as dependency shells only; full reporting and UAE document workflows are post-demo scope.
- POS barcode scanning is wired; for the demo the click/select batch workflow is the validated path.
- Credit exposure blocking requires the new sale to push the customer past their credit limit.
- Email/outgoing integrations and payment gateways are disabled in demo.
- Off-server R2 backups require credentials that have not yet been supplied.

## Recovery

If the POS session or demo data becomes inconsistent:

```bash
cd /opt/mna-odoo-erp
# Backup first
scripts/backup.sh production mna_demo

# Reset demo database from scratch
docker compose -f docker-compose.production.yml exec db dropdb -U odoo mna_demo
docker compose -f docker-compose.production.yml exec db createdb -U odoo mna_demo
docker compose -f docker-compose.production.yml exec odoo \
    odoo-server -c /etc/odoo/odoo.conf -i mna_pos -d mna_demo --stop-after-init --no-http
docker compose -f docker-compose.production.yml exec odoo \
    python3 /opt/mna-odoo-erp/scripts/seed_demo.py -d mna_demo
```

Never run seed scripts against `mna_production`.
