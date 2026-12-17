from odoo import fields, models


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    mna_purchase_type = fields.Selection(
        [('local', 'Local Purchase'), ('import', 'Import Purchase')],
        string='MNA Purchase Type',
        default='local',
        required=True,
    )

    def button_confirm(self):
        res = super().button_confirm()
        for order in self:
            order.order_line._mna_generate_batch()
        return res
