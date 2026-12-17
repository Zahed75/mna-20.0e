from odoo import _, api, fields, models
from odoo.tools import float_utils


class ResPartner(models.Model):
    _inherit = 'res.partner'

    @api.depends('mna_credit_limit')
    def _compute_mna_credit_exposure(self):
        for partner in self:
            exposure = partner._mna_compute_credit_exposure(partner.env.company)
            partner.mna_credit_exposure = exposure
            partner.mna_available_credit = partner.mna_credit_limit - exposure

    def _mna_compute_credit_exposure(self, company, currency=None):
        """Return exposure in company currency for the given company."""
        self.ensure_one()
        currency = currency or company.currency_id
        exposure = 0.0

        # 1. Posted outstanding receivables (account.move.line).
        aml_domain = [
            ('partner_id', '=', self.id),
            ('account_id.account_type', '=', 'asset_receivable'),
            ('parent_state', '=', 'posted'),
            ('company_id', '=', company.id),
            ('reconciled', '=', False),
        ]
        for aml in self.env['account.move.line'].sudo().search(aml_domain):
            exposure += aml.amount_residual_currency if aml.currency_id else aml.amount_residual

        # 2. Confirmed but uninvoiced Sales Orders.
        so_domain = [
            ('partner_id', '=', self.id),
            ('company_id', '=', company.id),
            ('state', '=', 'sale'),
            ('invoice_status', 'in', ('to invoice', 'no')),
        ]
        for so in self.env['sale.order'].sudo().search(so_domain):
            exposure += so.amount_total

        # 3. Unsettled credit POS orders not yet invoiced.
        pos_domain = [
            ('partner_id', '=', self.id),
            ('company_id', '=', company.id),
            ('state', 'in', ('paid', 'done', 'invoiced')),
            ('mna_is_credit_sale', '=', True),
            ('account_move', '=', False),
        ]
        for order in self.env['pos.order'].sudo().search(pos_domain):
            exposure += order.amount_total

        return currency.round(exposure)

    def _mna_has_overdue_invoices(self, company):
        """Return True if the partner has posted, unpaid customer invoices past due date."""
        self.ensure_one()
        today = fields.Date.context_today(self)
        domain = [
            ('partner_id', '=', self.id),
            ('move_type', '=', 'out_invoice'),
            ('state', '=', 'posted'),
            ('company_id', '=', company.id),
            ('invoice_date_due', '<', today),
            ('payment_state', 'in', ('not_paid', 'partial')),
        ]
        return bool(self.env['account.move'].sudo().search_count(domain, limit=1))

    def mna_get_credit_status(self, company=None, additional_amount=0.0):
        """Return dict with exposure, available credit, and block reason."""
        self.ensure_one()
        company = company or self.env.company
        exposure = self._mna_compute_credit_exposure(company)
        available = self.mna_credit_limit - exposure
        projected = exposure + additional_amount
        blocked = False
        reason = ''

        if self._mna_has_overdue_invoices(company):
            blocked = True
            reason = _("Customer has overdue invoices. Credit sales are blocked.")
        elif float_utils.float_compare(
            projected, self.mna_credit_limit, precision_rounding=company.currency_id.rounding
        ) > 0:
            blocked = True
            reason = (
                f"Credit limit exceeded. Limit: {self.mna_credit_limit:,.2f}, "
                f"Current exposure: {exposure:,.2f}, Projected: {projected:,.2f}"
            )
        return {
            'exposure': exposure,
            'available': available,
            'projected': projected,
            'blocked': blocked,
            'reason': reason,
        }
