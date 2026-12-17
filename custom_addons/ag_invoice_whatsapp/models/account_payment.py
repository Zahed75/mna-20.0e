import urllib.parse

from odoo import _, models
from odoo.exceptions import UserError
from odoo.tools import format_amount, format_date

from odoo.addons.ag_invoice_whatsapp.models.account_move import (
    DEFAULT_PAYMENT_MESSAGE,
    WHATSAPP_BASE_URL,
)


class AccountPayment(models.Model):
    _inherit = 'account.payment'

    def action_share_whatsapp(self):
        """Open a prefilled WhatsApp chat thanking the customer for a confirmed payment."""
        self.ensure_one()
        if self.payment_type != 'inbound':
            raise UserError(_("WhatsApp receipt sharing is only available on customer payments."))
        if self.state not in ('paid', 'reconciled'):
            raise UserError(_("Please confirm the payment before sharing the receipt via WhatsApp."))
        mobile = self.env['account.move']._format_whatsapp_number(
            self.partner_id.phone)
        if not mobile:
            raise UserError(_(
                "The customer '%s' has no mobile or phone number. "
                "Please add one on the contact before sharing via WhatsApp.",
                self.partner_id.name or _('Unknown'),
            ))
        invoices = self.reconciled_invoice_ids or self.invoice_ids
        invoice_names = ', '.join(invoices.mapped('name')) if invoices else _('your invoice')
        template = self.env['ir.config_parameter'].sudo().get_str(
            'ag_invoice_whatsapp.payment_message', DEFAULT_PAYMENT_MESSAGE)
        message = template.format(
            partner=self.partner_id.name or '',
            amount=format_amount(self.env, self.amount, self.currency_id),
            payment_date=format_date(self.env, self.date),
            invoices=invoice_names,
            company=self.company_id.name or '',
        )
        return {
            'type': 'ir.actions.act_url',
            'url': f"{WHATSAPP_BASE_URL}{mobile}?text={urllib.parse.quote(message, safe='')}",
            'target': 'new',
        }
