# WhatsApp Business API (`ag_whatsapp_api`)

User-friendly WhatsApp Cloud API integration for sending e-invoices and
receiving delivery statuses - works directly against Meta's
`graph.facebook.com` Cloud API. No Odoo proxy, no Enterprise subscription.

## The app

A top-level **WhatsApp** menu with three screens (visible to Accounting
Managers):

- **WhatsApp > Configuration** - one screen with everything Meta asks for:
  - *SENDING MESSAGES*: Enable toggle, App ID, App Secret, Phone Number ID,
    WhatsApp Business Account ID, Access Token, Invoice Template name.
  - Buttons: **Test Credentials** (live check against Meta) and
    **Synchronize Templates** (pulls your Meta templates into Odoo).
  - *RECEIVING MESSAGES*: the **Callback URL** to paste into Meta Business
    Suite and the auto-generated **Webhook Verify Token** (editable).
- **WhatsApp > Templates** - synced Meta templates with approval status.
- **WhatsApp > Messages** - webhook log (delivery/read statuses, incoming
  replies; last 500 events kept).

Sending: open a **posted customer invoice** -> header button
**"Send WhatsApp (API)"** -> the invoice PDF is uploaded and delivered to the
customer's WhatsApp (from the contact's Phone field, with country code)
inside your approved template.

## Meta setup (one-time, ~20 min)

1. <https://developers.facebook.com> -> *My Apps* -> create a **Business** app
   -> add the **WhatsApp** product.
2. **Meta Business Suite** -> Settings -> **System users** -> create a system
   user, assign your app (Full access), **Generate token** (permanent).
3. Copy from the app:
   - *WhatsApp -> API setup*: **Phone Number ID** and **WhatsApp Business
     Account ID** (WABA).
   - *App settings -> Basic*: **App ID** and **App Secret**.
4. Create the template: *WhatsApp -> Message Templates* -> name it
   `invoice_ready` -> Category **Utility** -> Header **Document** -> Body
   `Hello, your invoice {{1}} from Al Garshoub is attached.` -> wait for
   **APPROVED**.
5. In Odoo: **WhatsApp > Configuration** -> fill the fields -> **Test
   Credentials** -> **Synchronize Templates** -> set *Invoice Template*.
6. Webhook (optional, for statuses/replies): in Meta Business Suite paste the
   **Callback URL** and **Webhook Verify Token** from the Odoo configuration
   screen and subscribe to *messages*. On localhost use an ngrok tunnel and
   put its URL into `web.base.url` first.

## Pricing

Meta bills per conversation (utility template messages); a free monthly tier
per number applies. See Meta's UAE pricing page.

## Security note

The App Secret and Access Token are stored in Odoo's database. Restrict the
WhatsApp menu to trusted managers (Accounting Manager group by default).
