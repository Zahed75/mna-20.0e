{
    'name': 'Invoice WhatsApp Share',
    'author': 'Garshoub',
    'version': '20.0.1.0.0',
    'category': 'Accounting',
    'summary': 'Paid/Unpaid column on invoices and WhatsApp sharing of invoices and payment receipts',
    'description': """
Invoice WhatsApp Share
======================
* Customer invoice list (and bills/credit notes list): the Payment Status
  (payment_state) column is forced visible right after the invoice number,
  with row decorations - red = Not Paid, orange = Partially Paid,
  green = In Payment / Paid.
* "Share via WhatsApp" button on the customer invoice form and in the
  invoice list header (group Accounting / Billing): opens a prefilled
  https://wa.me chat on the customer's mobile with the invoice number,
  total, due date and a payment link. Friendly warning when the customer
  has no mobile number.
* "Share Receipt via WhatsApp" button on confirmed inbound payments:
  sends a "Thank you for your payment" message with amount, date and the
  reconciled invoice(s).
* Pure WhatsApp URL scheme - no external API, no paid service. Message
  templates are stored in system parameters and can be adjusted by the
  administrator (see README).
""",
    'depends': ['account'],
    'data': [
        'security/ir.access.csv',
        'data/whatsapp_message_data.xml',
        'views/account_move_views.xml',
        'views/account_payment_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
