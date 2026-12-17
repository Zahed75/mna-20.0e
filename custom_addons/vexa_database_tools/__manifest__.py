{
    'name': 'VexaNext Database Tools',
    'author': 'VexaNext',
    'version': '20.0.1.0.0',
    'category': 'Technical',
    'summary': 'One-click database backup, download, and scheduled auto-backup',
    'description': """
VexaNext Database Tools
=======================
* Download a full backup (dump.sql + filestore) from the UI as a ZIP.
* Scheduled auto-backup to a folder on disk with retention (keep last N).
* Database info: name, Odoo version, last backup time.

Visible only to system administrators. Compatible with Odoo 19 and 20.
""",
    'depends': ['base'],
    'data': [
        'data/db_config_data.xml',
        'views/db_config_views.xml',
    ],
    'post_init_hook': 'post_init_hook',
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
