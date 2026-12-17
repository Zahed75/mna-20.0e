from odoo import api, fields, models


class PosOrderLine(models.Model):
    _inherit = 'pos.order.line'

    mna_lot_id = fields.Many2one('stock.lot', string='Batch/Lot', index=True)

    @api.model
    def _load_pos_data_fields(self, config):
        fields = super()._load_pos_data_fields(config)
        fields.append('mna_lot_id')
        return fields
