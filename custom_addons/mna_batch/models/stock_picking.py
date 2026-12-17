from odoo import api, fields, models


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    mna_is_grn = fields.Boolean(
        string='Is GRN',
        compute='_compute_mna_is_grn',
        store=True,
    )

    @api.depends('picking_type_id')
    def _compute_mna_is_grn(self):
        for picking in self:
            picking.mna_is_grn = picking.picking_type_id.code == 'incoming'

    def _action_done(self):
        res = super()._action_done()
        for picking in self:
            if picking.mna_is_grn:
                picking._mna_update_batch_receipt()
        return res

    def _mna_update_batch_receipt(self):
        for move in self.move_ids_without_package:
            for line in move.move_line_ids:
                if line.lot_id:
                    received = line.lot_id.mna_qty_received + line.quantity
                    accepted = line.lot_id.mna_qty_accepted + line.quantity
                    state = 'received' if move.quantity >= move.product_uom_qty - 0.0001 else 'partial'
                    line.lot_id.write({
                        'mna_qty_received': received,
                        'mna_qty_accepted': accepted,
                        'mna_batch_state': state,
                    })
