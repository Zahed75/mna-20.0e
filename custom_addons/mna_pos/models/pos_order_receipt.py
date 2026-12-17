from odoo import models


class PosOrderReceipt(models.AbstractModel):
    _inherit = 'pos.order.receipt'

    def _order_receipt_generate_line_data(self):
        lines = super()._order_receipt_generate_line_data()
        Lot = self.env['stock.lot']
        for data in lines:
            lot_id = data.get('mna_lot_id')
            if lot_id:
                lot = Lot.browse(lot_id)
                data['mna_lot_name'] = lot.name if lot.exists() else ''
            else:
                data['mna_lot_name'] = ''
        return lines
