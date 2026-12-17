from odoo import api, fields, models, _
from odoo.exceptions import UserError


class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    mna_lot_id = fields.Many2one('stock.lot', string='Generated Batch/Lot', copy=False, index=True)
    mna_batch_required = fields.Boolean(
        string='Batch Required',
        compute='_compute_mna_batch_required',
        store=True,
    )

    @api.depends('product_id')
    def _compute_mna_batch_required(self):
        for line in self:
            line.mna_batch_required = bool(line.product_id and line.product_id.tracking in ('lot', 'serial'))

    def _mna_generate_batch(self):
        Lot = self.env['stock.lot']
        Seq = self.env['mna.batch.sequence']
        for line in self.filtered('mna_batch_required'):
            if line.mna_lot_id:
                continue
            if not line.order_id.partner_id.mna_vendor_code:
                raise UserError(_('Vendor %s has no MNA vendor code.', line.order_id.partner_id.name))

            seq = Seq.allocate(
                purchase_type=line.order_id.mna_purchase_type,
                vendor_code=line.order_id.partner_id.mna_vendor_code,
                batch_date=fields.Date.context_today(line),
                purchase_order_id=line.order_id.id,
                company_id=line.company_id.id,
            )

            lot = Lot.create({
                'name': seq.name,
                'product_id': line.product_id.id,
                'company_id': line.company_id.id,
                'mna_batch_barcode': seq.name,
                'mna_purchase_type': line.order_id.mna_purchase_type,
                'mna_vendor_id': line.order_id.partner_id.id,
                'mna_purchase_order_id': line.order_id.id,
                'mna_purchase_line_id': line.id,
                'mna_batch_date': fields.Date.context_today(line),
                'mna_batch_state': 'draft',
            })
            line.mna_lot_id = lot.id
