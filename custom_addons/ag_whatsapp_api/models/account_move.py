import re

import requests

from odoo import _, models
from odoo.exceptions import UserError

from .whatsapp_config import GRAPH_API


class AccountMove(models.Model):
    _inherit = 'account.move'

    def action_send_whatsapp_api(self):
        """Upload the invoice PDF and send it via the WhatsApp Cloud API."""
        self.ensure_one()
        if self.move_type != 'out_invoice':
            raise UserError(_('Only customer invoices can be sent by WhatsApp.'))
        if self.state != 'posted':
            raise UserError(_('Post the invoice before sending it by WhatsApp.'))

        config = self.env['ag.whatsapp.config'].get_config()
        if not config.enabled:
            raise UserError(_('WhatsApp is disabled. Enable it in the WhatsApp app > Configuration.'))
        if not (config.access_token and config.phone_number_id):
            raise UserError(_(
                'WhatsApp credentials are incomplete. Open the WhatsApp app > '
                'Configuration and fill in the Access Token and Phone Number ID.'))
        token = config.access_token
        phone_id = config.phone_number_id
        template = config.template_name

        number = re.sub(r'\D', '', self.partner_id.phone or '')
        if number.startswith('00'):
            number = number[2:]
        if not number:
            raise UserError(_(
                "The customer '%s' has no phone number. Please add one on the "
                'contact.', self.partner_id.name))

        headers = {'Authorization': 'Bearer %s' % token}

        pdf_content, _report_type = self.env['ir.actions.report'].sudo()._render_qweb_pdf(
            'account.report_invoice', [self.id])
        filename = '%s.pdf' % self.name.replace('/', '-')
        media = requests.post(
            '%s/%s/media' % (GRAPH_API, phone_id),
            headers=headers,
            data={'messaging_product': 'whatsapp'},
            files={'file': (filename, pdf_content, 'application/pdf')},
            timeout=60,
        )
        media_data = config._handle_meta_response(media, _('media upload'))
        media_id = media_data.get('id')
        if not media_id:
            raise UserError(_('WhatsApp media upload returned no media ID.'))

        if template:
            payload = {
                'messaging_product': 'whatsapp',
                'to': number,
                'type': 'template',
                'template': {
                    'name': template,
                    'language': {'code': 'en'},
                    'components': [
                        {
                            'type': 'header',
                            'parameters': [{
                                'type': 'document',
                                'document': {'id': media_id, 'filename': filename},
                            }],
                        },
                        {
                            'type': 'body',
                            'parameters': [{'type': 'text', 'text': self.name}],
                        },
                    ],
                },
            }
        else:
            # TODO(business): free-form messages only work inside the 24h
            # customer service window; pick an approved template for cold sends.
            payload = {
                'messaging_product': 'whatsapp',
                'to': number,
                'type': 'document',
                'document': {
                    'id': media_id,
                    'filename': filename,
                    'caption': _('Invoice %s - %s', self.name, self.currency_id.format(self.amount_total)),
                },
            }

        response = requests.post(
            '%s/%s/messages' % (GRAPH_API, phone_id),
            headers=dict(headers, **{'Content-Type': 'application/json'}),
            json=payload,
            timeout=60,
        )
        data = config._handle_meta_response(response, _('message send'))
        self.message_post(body=_(
            'WhatsApp message sent to %s (message id: %s).',
            number, data.get('messages', [{}])[0].get('id', 'n/a')))
        return True













