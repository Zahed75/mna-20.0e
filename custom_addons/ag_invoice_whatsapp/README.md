# Invoice WhatsApp Share

Paid/Unpaid payment-status column on the invoice list and WhatsApp sharing of
customer invoices and payment receipts. Compatible with Odoo 18, 19 and 20
(Community), one codebase.

## Features

- **Invoice list** (Accounting > Customers > Invoices, and the shared
  invoices/bills/credit notes list): the *Payment Status* (`payment_state`)
  column is forced visible right after the invoice number, with row
  decorations:
  - red = Not Paid (posted),
  - orange = Partially Paid,
  - green = In Payment / Paid.
- **Share via WhatsApp** on customer invoices and credit notes:
  - form header button on the invoice (posted customer documents only),
  - list header button (visible on customer invoice lists),
  - both restricted to the *Billing* group (`account.group_account_invoice`),
  - opens `https://wa.me/<customer mobile digits>?text=<urlencoded message>`
    in a **new browser tab** via `ir.actions.act_url` (target `new`) — no
    controller, no external API, no paid service,
  - message contains: customer greeting, invoice number, total (formatted in
    invoice currency), due date and a payment link (portal payment link from
    `account_payment` when installed, portal access URL otherwise),
  - if the customer has no mobile/phone number, a friendly `UserError` tells
    the user to add one on the contact (nothing breaks).
- **Share Receipt via WhatsApp** on confirmed inbound payments:
  - form header button and list header button on customer payments
    (state Paid/Reconciled),
  - sends a "Thank you for your payment" message with amount, payment date
    and the reconciled invoice number(s).

## Installation

1. Keep/copy the module folder in your `custom_addons` addons path.
2. Update the app list and install **Invoice WhatsApp Share** (it
   auto-installs `account`; the online payment link is provided by the
   standard `account_payment` app when installed).

## Configuration

Message templates are system parameters (Settings > Technical > System
Parameters, `noupdate="1"` so they survive module upgrades):

- `ag_invoice_whatsapp.invoice_message` — placeholders:
  `{partner}` `{number}` `{amount}` `{due_date}` `{payment_link}` `{company}`
- `ag_invoice_whatsapp.payment_message` — placeholders:
  `{partner}` `{amount}` `{payment_date}` `{invoices}` `{company}`

Phone numbers: only digits are kept (`+`, spaces, dashes are stripped; a
leading `00` international prefix is dropped). Full international numbers
(e.g. `+9715...`) work out of the box.
See `# TODO(business):` in `models/account_move.py` for the open question
about auto-prefixing local UAE mobiles (e.g. `050...` -> `97150...`).

## Security

The module adds no new models and no record rules
(`security/ir.access.csv` is intentionally header-only). All buttons are
limited to `account.group_account_invoice`.

## Notes

- Sharing uses the plain WhatsApp URL scheme (`wa.me`); it requires
  WhatsApp (app or Web) on the user's device but no API keys or gateways.
- List-header buttons only act on the selected record; sharing multiple
  invoices at once is not supported (the method raises a friendly error
  via `ensure_one`).
