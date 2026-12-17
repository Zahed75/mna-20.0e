# -*- coding: utf-8 -*-
{
    'name': 'VexaNext Knowledge Fix',
    'version': '20.0.1.0.0',
    'category': 'Hidden',
    'summary': 'Guard Knowledge sidebar dropdown against missing article data',
    'description': """
        Fixes a stock Odoo 20 client error in the Knowledge app sidebar:
        "Cannot read properties of undefined (reading 'last_edition_date')"
        raised by KnowledgeSidebarRow.onDropdownOpen when the article is
        transiently missing from the client store. The dropdown open handler
        is patched to no-op in that case instead of crashing.
    """,
    'depends': ['knowledge'],
    'assets': {
        'web.assets_web': [
            'vexanext_knowledge_fix/static/src/js/sidebar_row_patch.js',
        ],
    },
    'installable': True,
    'application': False,
    'author': 'MNA',
 'LGPL-3',
}
