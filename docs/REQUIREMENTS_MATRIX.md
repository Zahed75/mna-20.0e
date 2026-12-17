# MNA Requirements Traceability Matrix

Source BRD: user-supplied implementation prompt dated 2026-12-17 (treated as authoritative because no separate `MNA_Odoo20_Schema_Design.pdf`, `MNA_Odoo20_Solution_Proposal.pdf`, or `Pasted markdown(5).md` were found in the workspace).

Legend:
- `Bxx` = execution batch
- `MNA` = custom addon
- `ODOO` = standard/Enterprise feature
- `PENDING` = not yet started
- `IN_PROGRESS` = source/config drafted
- `DONE` = built and locally validated (runtime verification blocked by missing SSH/Docker)
- `BLOCKED` = cannot proceed without external dependency

| BRD Requirement | Proposal Task | Register ID | Standard Odoo | Required Configuration | Custom Addon | Model / Field | Test Case | Status |
|---|---|---|---|---|---|---|---|---|
| Verify Odoo 20 Enterprise source and licensing | B00 | REG-VER-001 | Odoo 20.0 Community source present in `odoo/`; Enterprise addons present in `odoo/addons/*_enterprise` | Confirm license/subscription with Odoo SA; repo is currently public | N/A | `odoo.release.version_info` | Source version = 20.0.0 FINAL | DONE with risk noted |
| Inspect Linux VPS / aaPanel | B00 | REG-INF-001 | N/A | SSH access to server IP / hostname | N/A | N/A | Reach `mna.syscomatic.io` via SSH | BLOCKED: port 22 no route from this environment |
| Deploy Docker production stack | B01 | REG-INF-002 | Docker + PostgreSQL 16 | `docker-compose.production.yml`, `.env`, `odoo.conf` | N/A | N/A | Containers start, health checks pass | IN_PROGRESS |
| Configure aaPanel Nginx reverse proxy + SSL | B01 | REG-INF-003 | Nginx on aaPanel | `config/nginx/mna.conf.template` | N/A | N/A | `https://mna.syscomatic.io` reachable | BLOCKED: needs VPS access |
| Separate production / demo / staging DBs | B01 | REG-INF-004 | Odoo multi-database | `dbfilter`, `db_name`, `list_db=False` | N/A | `ir.config_parameter` | Only intended DB served per host | IN_PROGRESS |
| Backup and restore tested | B01 | REG-INF-005 | `pg_dump`, `pg_restore`, filestore copy | `scripts/backup.sh`, `scripts/restore.sh` | N/A | N/A | Restore to isolated DB succeeds | PENDING |
| Install Accounting, Sales, Purchase, Inventory, Barcode, POS, Contacts, Project, Analytic, Documents, Sign, Approvals, Employees, Attendances, UAE localization, Landed Costs, Dropshipping | B02 | REG-STD-001 .. REG-STD-016 | Corresponding Odoo 20 Enterprise modules | Company UAE, currency AED, timezone Asia/Dubai, COA from `l10n_ae` | N/A | `res.company`, `account.chart.template`, `stock.warehouse` | Modules install, COA loads | PENDING |
| Configure warehouses, locations, UoMs, products, partners, taxes, fiscal positions, journals, payment terms | B02 | REG-STD-017 .. REG-STD-025 | Standard master data models | Demo dataset + migration templates | `mna_base`, `mna_batch` | `product.template`, `res.partner`, `uom.uom`, `account.tax` | Master data loads idempotently | PENDING |
| MNA security groups and partner controls | B03 | REG-SEC-001 | `res.groups`, `ir.model.access`, `ir.rule` | Groups: Sales, Operations, Finance, Admin + manager variants | `mna_base` | `res.partner.mna_vendor_code`, `mna.kyc.document` | Users can only access allowed companies/records | IN_PROGRESS |
| Vendor code, approved supplier, customer KYC, trade license, credit block, credit exposure | B03 | REG-SEC-002 .. REG-SEC-006 | Partner extension | KYC workflow Draft → Submitted → Approved/Rejected/Suspended | `mna_base` | `res.partner` extended fields, `mna.kyc.document`, `mna.kyc.review` | KYC expiry blocks credit sales | IN_PROGRESS |
| Duplicate detection, cancellation reasons/logs, audit logs | B03 | REG-SEC-007 .. REG-SEC-009 | Wizard + log models | On-demand duplicate check wizard | `mna_base` | `mna.partner.duplicate.wizard`, `mna.cancel.reason`, `mna.cancel.log`, `mna.audit.log` | Cancellation and audit logs append-only | IN_PROGRESS |
| Purchase-order-driven batch generation | B04 | REG-BAT-001 | `stock.lot` | Extend `stock.lot` with MNA fields; do not create separate batch master | `mna_batch` | `stock.lot` extended, `purchase.order.line` extension | PO confirm creates `stock.lot` with unique name | IN_PROGRESS |
| Batch number format `{LP|IP}-{VENDOR_CODE}-{DDMMYY}-{SEQ}` | B04 | REG-BAT-002 | Sequence | `mna.batch.sequence` transaction-safe per vendor/date/type | `mna_batch` | `mna.batch.sequence` | Concurrent PO confirmations produce no duplicates | IN_PROGRESS |
| GRN / partial receipt / rejected stock | B04 | REG-BAT-003 .. REG-BAT-005 | `stock.picking`, `stock.move.line` | Prefill lot on receipt; rejected qty to inspection location | `mna_batch` | `stock.picking` extension, `stock.move.line` lot linkage | Accepted qty saleable; rejected qty not saleable | IN_PROGRESS |
| Barcode labels (Code128) | B04 | REG-BAT-006 | QWeb report | Batch label report with Code128 | `mna_batch` | `report.mna_batch_label` | Label renders and scans | IN_PROGRESS |
| Landed cost allocation to batch | B05 | REG-CST-001 | `stock.landed.cost` | `mna.landed.cost.lot.alloc` allocation methods | `mna_costing` | `mna.landed.cost.lot.alloc`, `mna.batch.ledger` | Allocation total equals source cost line | PENDING |
| Batch ledger and P&L analytical events | B05 | REG-CST-002 .. REG-CST-003 | Analytic accounting | Idempotent event posting by source model/ID/type/lot | `mna_costing` | `mna.batch.ledger`, `mna.batch.pnl` | No duplicate revenue/COGS | PENDING |
| Mixed fulfilment sales orders | B09 | REG-SRC-001 | `sale.order`, `purchase.order` | `mna.fulfilment.line` per SO line | `mna_sales_sourcing` | `mna.fulfilment.line`, `mna.delivery.acceptance` | 10k order split 7k WH + 3k supplier; acceptance 2.4k/600 | PENDING |
| Customer credit exposure and override | B06/B09 | REG-SRC-002 | Partner ledger + SO + POS | Exposure = AR + confirmed uninvoiced SO + unsettled credit POS | `mna_sales_sourcing` | `mna.credit.override` | Over-limit blocked; manager override audited | PENDING |
| Daily book and customer consumption | B10 | REG-REP-001 | SQL reporting views | `mna.daybook.line`, `mna.customer.consumption` | `mna_daybook` | Reporting models | Date-range filters and exports | PENDING |
| UAE trade-license / VAT / signed docs / tax invoice | B11 | REG-DOC-001 | `documents`, `sign`, `l10n_ae` | Expiry reminders, signed bill workflow | `mna_uae_docs` | Document link models | Reminders sent before expiry | PENDING |
| POS batch-first workflow | B07 | REG-POS-001 | Odoo 20 POS OWL | Extend `pos.config`, `pos.order`, `pos.order.line` | `mna_pos` | `pos.config.mna_scan_lot_required`, `pos.order.line.mna_lot_id` | Scan batch → line with lot | IN_PROGRESS |
| POS stock validation | B07 | REG-POS-002 | POS + stock | Server-side lot availability check before payment | `mna_pos` | `pos.order` backend validation | Missing/depleted batch blocked | IN_PROGRESS |
| POS customer and credit control | B07 | REG-POS-003 | Partner + accounting | Display KYC/limit/exposure; credit override | `mna_pos` | `pos.order.mna_credit_override_id` | Cash/card/credit sales work | IN_PROGRESS |
| POS receipt / tax invoice (80mm, A4) | B07 | REG-POS-004 | QWeb reports | Thermal + A4 invoice templates | `mna_pos` | QWeb reports | Values reconcile to posting | IN_PROGRESS |
| POS refunds and cancellations | B07 | REG-POS-005 | POS refund flow | Return with original batch reference and reason | `mna_pos` | `pos.order` refund extension | Refund reverses stock + ledger | IN_PROGRESS |
| Demo dataset (purchase → batch → GRN → POS sale) | B08 | REG-DEMO-001 | ORM data creation | `scripts/seed_demo.py` | All MNA modules | Demo products/partners/batches | End-to-end demo flow executes | PENDING |
| Migration tooling / opening balances | B12 | REG-MIG-001 | ORM import templates | `migrations/` templates + validation | `mna_base` etc. | CSV/ORM loaders | Dry-run and idempotent import | PENDING |

## Missing / conflicting requirements recorded

1. **BRD source documents not in workspace**: `MNA_Odoo20_Schema_Design.pdf`, `MNA_Odoo20_Solution_Proposal.pdf`, `Pasted markdown(5).md` not found. Using the user prompt as the implementation-scope BRD.
2. **FigJam ERD access**: No Figma MCP/API access available in this environment. ERD baseline is the schema described in the prompt; PDF not present.
3. **Eleven Sales Order statuses**: The prompt references "the full operational BRD" may contain 11 SO statuses. Those statuses are not in the supplied scope; not invented.
4. **Enterprise licensing / public repository**: Enterprise addons are present in `odoo/addons/`. The remote `origin` is a public GitHub repository. This violates Odoo Enterprise licensing and the instruction to keep Enterprise source private. **Action required**: make the repository private or remove Enterprise source before any public release.
5. **Server access**: SSH port 22 to `mna.syscomatic.io` is unreachable from this environment. Deployment and runtime verification are blocked until authorized access is restored or a jump host/VPN is provided.
6. **Local runtime environment**: This macOS machine has Python 3.15.2 (outside Odoo 20 supported 3.12–3.14) and no Docker daemon. Local Odoo execution and Docker builds cannot be verified here.
