{
    'name': 'VexaNext Gmail SMTP',
    'author': 'VexaNext',
    'version': '20.0.1.0.0',
    'category': 'Discuss',
    'summary': 'Preconfigured Gmail outgoing mail server with editable credentials',
    'description': """
VexaNext Gmail SMTP Setup
=========================
* Creates an outgoing mail server preconfigured for Gmail (smtp.gmail.com:465).
* Adds a General Settings panel so the Gmail account and app password can be
  changed without developer mode.
* All users send outgoing mail through this server by default.
""",
    'depends': ['base_setup', 'mail'],
    'data': [
        'data/mail_server_data.xml',
        'views/res_config_settings_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
