from odoo import api, models


class StockLot(models.Model):
    _inherit = ['stock.lot', 'pos.load.mixin']

    @api.model
    def _load_pos_data_domain(self, data):
        # Only load saleable batches for the current company.
        return [
            ('company_id', '=', self.env.company.id),
            ('mna_batch_state', 'not in', ('cancelled', 'depleted')),
        ]
