{
    'name': 'VexaNext Social: own Meta app only',
    'author': 'VexaNext',
    'version': '20.0.1.0.0',
    'category': 'Marketing/Social Marketing',
    'summary': 'Connect Facebook and Instagram through the VexaNext Meta app, never through Odoo IAP',
    'description': """
Facebook and Instagram accounts are connected with the database's own Meta app
(App ID + App Secret in Social Marketing settings). Without them, Odoo silently
falls back to Odoo's IAP app; this module stops with a clear message instead, and
refuses to start the Meta login from a non-HTTPS base URL (e.g. localhost), which
Meta rejects as a redirect URI.
""",
    'depends': ['social_facebook', 'social_instagram'],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
