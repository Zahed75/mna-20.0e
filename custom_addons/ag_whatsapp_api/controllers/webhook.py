from odoo import http
from odoo.http import request

from odoo.addons.whatsapp.controller.main import Webhook


class WhatsAppWebhook(http.Controller):

    @http.route('/whatsapp/webhook', type='http', auth='public', methods=['GET'], csrf=False)
    def webhook_verify(self, **kw):
        """Meta webhook subscription handshake (Callback URL / Verify Token)."""
        mode = kw.get('hub.mode')
        token = kw.get('hub.verify_token')
        challenge = kw.get('hub.challenge')
        config = request.env['ag.whatsapp.config'].sudo().search([], limit=1)
        expected = config.verify_token if config else ''
        if mode == 'subscribe' and expected and token == expected:
            return request.make_response(challenge or '')
        return request.make_response('Forbidden', status=403)

    @http.route('/whatsapp/webhook', type='http', auth='public', methods=['POST'], csrf=False)
    def webhook_events(self, **kw):
        """Hand signed Meta events to Odoo's WhatsApp engine, which checks the signature."""
        Webhook().webhookpost()
        return request.make_response('ok')
