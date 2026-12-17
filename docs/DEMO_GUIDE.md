# MNA Client Demonstration Guide

Date: 2026-12-18 (scheduled)
Target: 15–20 minute live walkthrough

## URLs

- Production (not for demo transactions): `https://mna.syscomatic.io`
- Demo environment (when DNS/SSL configured): `https://demo.mna.syscomatic.io`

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
   docker compose -f docker-compose.production.yml up -d --build
   ```
3. Install modules on `mna_demo`:
   ```bash
   scripts/bootstrap.sh production mna_demo base
   scripts/install_modules.sh production mna_demo mna_base,mna_batch,mna_pos
   ```
4. Seed demo data:
   ```bash
   docker compose -f docker-compose.production.yml exec odoo \
       python3 scripts/seed_demo.py -d mna_demo
   ```
5. Open a POS session for the demo shop.
6. Print a few batch barcode labels from `Inventory → Lots/Serial Numbers`.

## Demonstration Flow

### 1. Purchase Order → Automatic Batch Generation

- Navigate to **Purchase → Orders → Purchase Orders**.
- Open `PO-LOCAL-DEMO` (Local Fresh Produce LLC).
- Confirm the PO.
- Show the generated batch numbers on the PO lines, e.g. `LP-LOC001-181226-001`.
- Open the second PO `PO-IMPORT-DEMO` and confirm to show import batch format `IMP001`.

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

### 4. POS Batch Scan Sale

- Open **Point of Sale** and start a session.
- Select customer **Green Mart Wholesale**.
- Scan or select batch `LP-LOC001-181226-001` (Fresh Tomatoes).
- Enter quantity (e.g., 10 kg).
- Show batch reference and available quantity on the order line.
- Select payment method **Cash** and validate.
- Print receipt / A4 invoice.

### 5. Negative Validation Scenarios

- Try to sell without selecting a batch for a lot-tracked product → blocked.
- Try quantity greater than available → blocked.
- Select **Small Café (Restricted Credit)** and attempt a credit sale over AED 100 → blocked.
- Show manager credit override flow (if implemented).

### 6. Stock Update and Accounting

- Return to **Inventory → Lots/Serial Numbers**.
- Show sold quantity increased, available decreased.
- Open **Accounting → Journal Entries** and show the POS sale posting.

### 7. Batch Profitability (analytical only)

- Open the batch form and summarize purchase cost vs. revenue.
- Note that full batch P&L is implemented in `mna_costing` for post-demo.

## Expected Demo References

| Item | Reference |
|---|---|
| Local supplier | Local Fresh Produce LLC (`LOC001`) |
| Import supplier | Global Produce Imports (`IMP001`) |
| Approved customer | Green Mart Wholesale |
| Restricted customer | Small Café (Restricted Credit) |
| Demo product | Fresh Tomatoes, Potatoes, Green Apples |
| Local batch example | `LP-LOC001-181226-001` |
| Import batch example | `IP-IMP001-181226-001` |

## Known Limitations for the Demo

- `mna_costing`, `mna_sales_sourcing`, `mna_daybook`, and `mna_uae_docs` are dependency shells for the architecture; their full functionality is not yet implemented.
- Credit exposure calculation is a placeholder; real exposure requires posted AR + SO + POS integration.
- POS OWL extensions are minimal; full lot selection UI is a post-demo enhancement.
- Email/outgoing integrations and payment gateways are disabled in demo.

## Recovery

If the POS session or demo data becomes inconsistent:

```bash
# Reset demo database from scratch
scripts/bootstrap.sh production mna_demo base
scripts/install_modules.sh production mna_demo mna_base,mna_batch,mna_pos
docker compose -f docker-compose.production.yml exec odoo \
    python3 scripts/seed_demo.py -d mna_demo
```

Never run seed scripts against `mna_production`.
