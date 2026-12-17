from odoo import api, fields, models

MAX_STATUS_EVENTS = 500


class WhatsAppEvent(models.Model):
    _name = 'ag.whatsapp.event'
    _description = 'WhatsApp Webhook Event'
    _order = 'id desc'

    name = fields.Char(string='Reference', readonly=True, index=True)
    event_type = fields.Char(string='Event Type', readonly=True)
    is_incoming = fields.Boolean(string='Incoming', readonly=True, index=True)
    contact_name = fields.Char(string='Contact', readonly=True)
    phone = fields.Char(string='Phone', readonly=True)
    body = fields.Text(string='Message', readonly=True)
    payload = fields.Json(string='Payload', readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        events = super().create(vals_list)
        # Bound the log table: drop the oldest delivery statuses, never customer messages.
        status_domain = [('is_incoming', '=', False)]
        ids = self.sudo().search(status_domain, limit=1, offset=MAX_STATUS_EVENTS)
        if ids:
            self.sudo().search(status_domain + [('id', '<=', ids[0].id)]).unlink()
        return events

    @api.model
    def _message_body(self, message):
        """Return readable text for an incoming message of any type."""
        message_type = message.get('type', 'unknown')
        content = message.get(message_type)
        if not isinstance(content, dict):
            content = {}
        if message_type == 'text':
            return content.get('body', '')
        if message_type == 'button':
            return content.get('text', '')
        if message_type == 'interactive':
            reply = content.get('button_reply') or content.get('list_reply') or {}
            return reply.get('title', '')
        if content.get('caption'):
            return '[%s] %s' % (message_type, content['caption'])
        return '[%s]' % message_type

    @api.model
    def _log_webhook_payload(self, payload):
        """Store the statuses and messages of a Meta webhook call, skipping Meta's retries."""
        for entry in payload.get('entry', []):
            for change in entry.get('changes', []):
                value = change.get('value', {})
                names = {
                    contact.get('wa_id'): (contact.get('profile') or {}).get('name')
                    for contact in value.get('contacts', [])
                }
                for status in value.get('statuses', []):
                    self._log_event({
                        'name': status.get('id', 'status'),
                        'event_type': 'status:%s' % status.get('status', 'unknown'),
                        'is_incoming': False,
                        'phone': status.get('recipient_id', ''),
                        'payload': status,
                    })
                for message in value.get('messages', []):
                    sender = message.get('from', '')
                    self._log_event({
                        'name': message.get('id', 'message'),
                        'event_type': 'message:%s' % message.get('type', 'unknown'),
                        'is_incoming': True,
                        'contact_name': names.get(sender),
                        'phone': sender,
                        'body': self._message_body(message),
                        'payload': message,
                    })

    @api.model
    def _log_event(self, vals):
        if not self.search_count([('name', '=', vals['name']), ('event_type', '=', vals['event_type'])], limit=1):
            self.create(vals)
