import secrets

import requests

from odoo import _, api, fields, models
from odoo.exceptions import UserError

GRAPH_API = 'https://graph.facebook.com/v23.0'


class WhatsAppConfig(models.Model):
    _name = 'ag.whatsapp.config'
    _description = 'WhatsApp Business API Configuration'
    _rec_name = 'display_name2'

    display_name2 = fields.Char(compute='_compute_display_name2')
    enabled = fields.Boolean(string='Enable WhatsApp', default=False)
    app_id = fields.Char(string='App ID', help='Meta App ID, e.g. 123456789012345')
    app_secret = fields.Char(string='App Secret',
                             help='Meta App secret (used for advanced flows; keep it safe).')
    phone_number_id = fields.Char(string='Phone Number ID',
                                  help='From Meta app > WhatsApp > API setup, e.g. 123456789012345')
    business_account_id = fields.Char(string='WhatsApp Business Account ID',
                                      help='WABA ID, e.g. 1119908920630672')
    access_token = fields.Char(string='Access Token',
                               help='System user permanent token (starts with EAA...).')
    template_name = fields.Char(string='Invoice Template',
                                help='Approved template with a document header and one body '
                                     'parameter, e.g. "invoice_ready". Use "Synchronize Templates" '
                                     'to fetch your templates from Meta.')
    verify_token = fields.Char(string='Webhook Verify Token',
                               default=lambda self: secrets.token_urlsafe(12),
                               help='Paste this exact value into Meta Business Suite > WhatsApp > '
                                    'Configuration > Callback URL / Verify Token.')
    callback_url = fields.Char(compute='_compute_callback_url', string='Callback URL')
    template_count = fields.Integer(compute='_compute_template_count')

    key = fields.Char(default='config', required=True, index=True)

    _unique_config = models.Constraint(
        'unique(key)', 'Only one WhatsApp configuration is allowed.')

    def _compute_display_name2(self):
        for rec in self:
            rec.display_name2 = 'WhatsApp Business API'

    def _compute_callback_url(self):
        base = self.env['ir.config_parameter'].sudo().get_str('web.base.url') or ''
        for rec in self:
            rec.callback_url = (base.rstrip('/') + '/whatsapp/webhook') if base else \
                _('Set web.base.url first (Settings > System Parameters).')

    def _compute_template_count(self):
        Template = self.env['whatsapp.template'].sudo()
        for rec in self:
            rec.template_count = Template.search_count([])

    def write(self, vals):
        result = super().write(vals)
        for rec in self:
            rec._sync_chat_account()
        return result

    def _sync_chat_account(self):
        """Keep Odoo's WhatsApp engine on the credentials saved in this screen."""
        self.ensure_one()
        if not (self.enabled and self.app_id and self.app_secret and self.phone_number_id
                and self.business_account_id and self.access_token):
            return self.env['whatsapp.account']
        Account = self.env['whatsapp.account'].sudo().with_context(active_test=False)
        account = Account.search([('phone_uid', '=', self.phone_number_id)], limit=1)
        vals = {
            'name': 'VexaWP',
            'active': True,
            'app_uid': self.app_id,
            'app_secret': self.app_secret,
            'account_uid': self.business_account_id,
            'phone_uid': self.phone_number_id,
            'token': self.access_token,
        }
        if account:
            account.write(vals)
            return account
        return Account.create(vals)

    @api.model
    def get_config(self):
        config = self.sudo().search([], limit=1)
        if not config:
            raise UserError(_(
                'WhatsApp is not configured yet. Open the WhatsApp app > '
                'Configuration and fill in your Meta credentials.'))
        return config

    def action_test_credentials(self):
        """Call Meta with the stored token/phone ID and report the result."""
        self.ensure_one()
        if not (self.access_token and self.phone_number_id):
            raise UserError(_('Fill in the Access Token and Phone Number ID first.'))
        response = requests.get(
            '%s/%s' % (GRAPH_API, self.phone_number_id),
            params={'fields': 'display_phone_number,verified_name,quality_rating'},
            headers={'Authorization': 'Bearer %s' % self.access_token},
            timeout=30,
        )
        data = self._handle_meta_response(response, _('credential test'))
        phone = data.get('display_phone_number', '?')
        name = data.get('verified_name', '?')
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Connection successful'),
                'message': _('Connected as %s (%s). Quality: %s',
                             name, phone, data.get('quality_rating', 'n/a')),
                'type': 'success',
            },
        }

    def action_sync_templates(self):
        """Pull message templates from Meta into Odoo."""
        self.ensure_one()
        account = self._sync_chat_account()
        if not account:
            raise UserError(_('Enable WhatsApp and fill in all the credentials first.'))
        return account.button_sync_whatsapp_account_templates()

    def action_open_templates(self):
        return self.env['ir.actions.act_window']._for_xml_id('whatsapp.whatsapp_template_action')

    def _handle_meta_response(self, response, step):
        try:
            data = response.json()
        except ValueError:
            data = {}
        if response.status_code >= 400 or 'error' in data:
            error = data.get('error', {})
            raise UserError(_(
                'Meta API failed during %(step)s [HTTP %(code)s]: %(msg)s '
                '(code %(errcode)s, subcode %(subcode)s)',
                step=step, code=response.status_code,
                msg=error.get('message', response.text[:300]),
                errcode=error.get('code', '?'),
                subcode=error.get('error_subcode', '?')))
        return data
