from odoo import api, fields, models


class StockMoveLine(models.Model):
    _inherit = 'stock.move.line'

    mna_lot_id = fields.Many2one('stock.lot', string='MNA Batch', related='lot_id', store=True, readonly=False)

    @api.onchange('product_id')
    def _onchange_product_id_set_lot_domain(self):
        if self.product_id:
            return {'domain': {'lot_id': [('product_id', '=', self.product_id.id), ('mna_batch_state', 'not in', ('cancelled', 'depleted'))]}}
        return {}
