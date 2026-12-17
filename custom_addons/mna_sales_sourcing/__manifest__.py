{
    'name': 'MNA Sales Sourcing',
    'version': '1.0.0',
    'category': 'MNA',
    'sequence': 26,
    'summary': 'MNA mixed fulfilment, dropship acceptance, and customer credit control.',
    'depends': ['mna_costing', 'sale_stock', 'stock_dropshipping'],
    'data': [
        'security/ir.access.csv',
        'data/mna_credit_override_sequence.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'author': 'MNA',
    'license': 'LGPL-3',
}
