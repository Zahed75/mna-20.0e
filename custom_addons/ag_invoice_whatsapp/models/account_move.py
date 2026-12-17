import re
import urllib.parse

from odoo import _, api, models
from odoo.exceptions import UserError
from odoo.tools import format_amount, format_date

WHATSAPP_BASE_URL = 'https://wa.me/'

# Placeholders: {partner} {number} {amount} {due_date} {payment_link} {company}
DEFAULT_INVOICE_MESSAGE = (
    "Dear {partner},\n\n"
    "Please find invoice {number} for a total of {amount}, due on {due_date}.\n"
    "You can pay online here: {payment_link}\n\n"
    "Thank you,\n{company}"
)

# Placeholders: {partner} {amount} {payment_date} {invoices} {company}
DEFAULT_PAYMENT_MESSAGE = (
    "Dear {partner},\n\n"
    "Thank you for your payment of {amount} received on {payment_date} for {invoices}.\n\n"
    "Thank you,\n{company}"
)


class AccountMove(models.Model):
    _inherit = 'account.move'

    @api.model
    def _format_whatsapp_number(self, phone):
        """Normalize a phone number to digits for wa.me (wa.me wants digits only, no '+')."""
        number = re.sub(r'\D', '', phone or '')
        if number.startswith('00'):
            number = number[2:]
        # TODO(business): confirm the convention for local UAE mobiles stored without
        # country code (e.g. "0501234567") - decide whether to prefix 971 automatically.
        return number

    def _get_whatsapp_mobile(self):
        self.ensure_one()
        mobile = self._format_whatsapp_number(self.partner_id.phone)
        if not mobile:
            raise UserError(_(
                "The customer '%s' has no phone number. "
                "Please add one on the contact before sharing via WhatsApp.",
                self.partner_id.name or _('Unknown'),
            ))
        return mobile

    def _get_whatsapp_payment_link(self):
        self.ensure_one()
        payment_link = self._get_portal_payment_link()
        if not payment_link:
            payment_link = self.get_portal_url()
        return payment_link

    def _get_whatsapp_message(self):
        self.ensure_one()
        template = self.env['ir.config_parameter'].sudo().get_str(
            'ag_invoice_whatsapp.invoice_message', DEFAULT_INVOICE_MESSAGE)
        return template.format(
            partner=self.partner_id.name or '',
            number=self.name or '',
            amount=format_amount(self.env, self.amount_total, self.currency_id),
            due_date=format_date(self.env, self.invoice_date_due) if self.invoice_date_due else '',
            payment_link=self._get_whatsapp_payment_link(),
            company=self.company_id.name or '',
        )

    def action_share_whatsapp(self):
        """Open a prefilled WhatsApp chat with the invoice summary (form button / list header)."""
        self.ensure_one()
        if self.move_type not in ('out_invoice', 'out_refund', 'out_receipt'):
            raise UserError(_("WhatsApp sharing is only available on customer invoices and credit notes."))
        mobile = self._get_whatsapp_mobile()
        return {
            'type': 'ir.actions.act_url',
            'url': f"{WHATSAPP_BASE_URL}{mobile}?text={urllib.parse.quote(self._get_whatsapp_message(), safe='')}",
            'target': 'new',
        }
