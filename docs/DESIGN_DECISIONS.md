# MNA Design Decisions

Status: provisional for isolated demo; all accounting/tax decisions require MNA finance sign-off before go-live.

## D1 — Batch identity

**Decision**: Represent an MNA batch as the native Odoo `stock.lot` record. No separate `mna.batch` master table.

**Rationale**: Native lot traceability, barcode, expiry, and stock valuation already exist. Extending `stock.lot` avoids duplicating inventory logic and preserves Odoo's valuation engine.

**Fields added to `stock.lot`**: `mna_batch_barcode`, `mna_purchase_type`, `mna_vendor_id`, `mna_purchase_line_id`, `mna_batch_date`, `mna_batch_state`, `mna_qty_received`, `mna_qty_accepted`, `mna_qty_rejected`, `mna_qty_sold`, `mna_qty_wasted`, `mna_qty_available`.

## D2 — Batch number format

**Decision**: `{LP|IP}-{VENDOR_CODE}-{DDMMYY}-{SEQ}` where `LP`=Local Purchase, `IP`=Import Purchase.

**Open question**: Use PO date or goods-receipt date for the date segment? Provisional: PO confirmation date (the date the batch is created). Revisit if finance requires receipt-date numbering.

## D3 — Barcode payload

**Decision**: Code128 encoding of the `stock.lot.name` field.

**Open question**: GS1-128 with application identifiers (AI 10 lot, AI 15 best-before) may be required for retail customers. Provisional: plain Code128 until scanner hardware/retailer specifications are confirmed.

## D4 — Product UoM policy

**Decision**: Each product has a single default sale UoM and optional purchase UoM. Wholesale POS quantities are entered in the product's sale UoM (kg / carton / unit). UoM conversions use Odoo's standard `uom.uom` ratios.

**Open question**: Whether a product can be sold in multiple UoMs on the same POS (e.g., kg and carton) without separate product variants. Provisional: one sale UoM per product for demo simplicity.

## D5 — Inventory valuation method

**Decision**: Use native Odoo FIFO or AVCO at product category level, with lot tracking enabled. Per-lot valuation is not implemented as a custom engine; the batch ledger is analytical only.

**Rationale**: The batch ledger tracks purchase cost, landed cost, revenue, COGS, returns, and wastage for operational P&L. Financial accounting remains Odoo's standard stock valuation and COGS postings.

## D6 — Customer credit block stage

**Decision**: Configurable at order, delivery, or invoice stage. For POS, block at payment/finalization. For Sales Orders, block at confirmation (order stage) by default.

**Open question**: Whether delivery-stage blocking should reserve stock while waiting for credit approval. Provisional: no reservation for blocked orders; manager override releases the block.

## D7 — Rejected goods ownership and loss treatment

**Decision**: Rejected quantity is moved to a dedicated `Vendor Rejected / Inspection` stock location under the same warehouse but not counted as saleable. Once the supplier accepts the return, a stock return pickings generates the corresponding supplier claim/credit note.

**Open question**: Who bears loss for rejected goods before supplier collection? Provisional: loss recorded in batch ledger as rejection loss; financial credit note processed when supplier accepts.

## D8 — Customer return inspection policy

**Decision**: Customer returns are received into a `Customer Returns / Inspection` location. After QA, they are either returned to saleable stock with a new lot or scrapped/wasted.

**Open question**: Whether returned goods retain the original batch number. Provisional: original batch number is preserved on the return move for traceability; if resold, a new lot may be created depending on QA.

## D9 — Project-to-batch analytical allocation

**Decision**: Use Odoo's native analytic distribution on purchase and sale lines. Batch ledger can store an analytic account reference for project-wise profitability.

**Open question**: Whether landed costs should be distributed across multiple projects/batches proportionally. Provisional: landed costs allocated to batches first; project allocation derived from batch ledger analytic account.

## D10 — Accounting recognition and reconciliation rules

**Decision**: All financial postings use Odoo's native journals, taxes, and stock valuation. Batch ledger is read-only/analytical and never posts to the general ledger.

**Reconciliation rules**:
- Inventory valuation account balance = sum of batch ledger purchase + landed - COGS - wastage ± returns (within rounding).
- Revenue account = sum of batch ledger revenue events.
- AR balance = customer exposure from posted invoices + confirmed SO + credit POS not yet invoiced.

## D11 — Tax-inclusive pricing

**Decision**: Use Odoo's `price_include=True` tax configuration where products are advertised tax-inclusive. Demo uses a 5% tax-inclusive example (AED 105 = AED 100 base + AED 5 VAT).

**Limitation**: Actual tax rates, exemptions, and TRN require MNA finance validation. No universal tax rate is applied to all products.

## D12 — POS offline behavior

**Decision**: Strict lot and credit validations require server connection. If the POS is offline, finalization is blocked with a clear message. Cash-only pre-payment may be allowed if configured, but lot/credit validation is deferred and reconciled on sync.

**Open question**: Whether to allow offline cash sales without lot validation. Provisional: block offline finalization for MNA POS to preserve batch traceability.
