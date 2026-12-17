{
    'name': 'MNA POS',
    'version': '1.0.0',
    'category': 'MNA',
    'sequence': 30,
    'summary': 'MNA wholesale POS: batch-first sales, stock validation, credit control, receipts.',
    'depends': [
        'mna_sales_sourcing',
        'point_of_sale',
        'account',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/pos_config_views.xml',
        'views/pos_order_views.xml',
        'reports/pos_receipt_templates.xml',
    ],
    'assets': {
        'point_of_sale._assets_pos': [
            'mna_pos/static/src/js/pos_lot_extension.js',
            'mna_pos/static/src/js/payment_validation.js',
            'mna_pos/static/src/scss/pos.scss',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
