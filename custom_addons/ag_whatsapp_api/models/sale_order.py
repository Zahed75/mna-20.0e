from odoo import _, models
from odoo.exceptions import UserError


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def _check_quoted_prices(self):
        lines = self.order_line.filtered(
            lambda line: line.product_template_id.wa_quote_required and not line.price_unit)
        if lines:
            raise UserError(_(
                'Enter the agreed price first. These products have no fixed price: %s.',
                ', '.join(lines.mapped('product_template_id.name'))))

    def action_quotation_send(self):
        self._check_quoted_prices()
        return super().action_quotation_send()

    def action_confirm(self):
        self._check_quoted_prices()
        return super().action_confirm()
