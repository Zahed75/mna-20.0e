{
    'name': 'VexaWP',
    'author': 'Garshoub',
    'version': '20.0.4.3.0',
    'category': 'Accounting',
    'summary': 'VexaWP — send e-invoices and messages through the Meta WhatsApp Cloud API',
    'description': """
VexaWP (custom WhatsApp Cloud API)
==================================
VexaWP: user-friendly WhatsApp Cloud API integration - no Odoo proxy and no
Enterprise subscription required.

* WhatsApp -> Configuration: enter App ID, App Secret, Phone Number ID,
  WhatsApp Business Account ID and Access Token (SENDING MESSAGES), see the
  Callback URL and Webhook Verify Token to paste into Meta Business Suite
  (RECEIVING MESSAGES), then click *Test Credentials*.
* *Synchronize Templates* pulls your approved Meta message templates into
  Odoo (WhatsApp -> Templates); pick one as the invoice template.
* Invoice form button "Send WhatsApp (API)": uploads the invoice PDF and
  sends it to the customer's WhatsApp inside the template.
* Webhook /whatsapp/webhook verifies Meta's handshake and logs delivery
  statuses and incoming replies (WhatsApp -> Messages).

* Chats, CRM and Sales: runs on Odoo's WhatsApp engine with the credentials
  saved here. Incoming messages open a chat in Discuss, where you can reply.
* Bulk Send and Products: send templates to a list of contacts and share
  products in open chats, or as the product offer template outside 24 hours.
  Stop promotions replies opt the contact out of further sends.
* /product-offer in a WhatsApp chat sends a catalog product in that chat, or as
  the approved template once the 24-hour window has closed.

Setup steps are in README.md.
""",
    'depends': ['account', 'product', 'sale', 'whatsapp', 'whatsapp_crm', 'whatsapp_sale', 'whatsapp_account'],
    'data': [
        'security/ir.access.csv',
        'data/whatsapp_config_data.xml',
        'data/whatsapp_template_data.xml',
        'views/whatsapp_config_views.xml',
        'views/whatsapp_template_views.xml',
        'views/whatsapp_event_views.xml',
        'views/account_move_views.xml',
        'views/whatsapp_chat_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'ag_whatsapp_api/static/src/**/*',
        ],
    },
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
