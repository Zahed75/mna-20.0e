from odoo import models


class PosSession(models.Model):
    _inherit = 'pos.session'

    def _load_pos_data_models(self, config):
        result = super()._load_pos_data_models(config)
        # Ensure stock.lot is available in POS data for batch selection.
        if 'stock.lot' not in result:
            result.append('stock.lot')
        return result
