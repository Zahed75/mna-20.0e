from odoo import api, fields, models, _
from odoo.exceptions import ValidationError



class StockLot(models.Model):
    _inherit = 'stock.lot'

    mna_batch_barcode = fields.Char(string='Batch Barcode', copy=False, index=True)
    mna_purchase_type = fields.Selection(
        selection=[('local', 'Local Purchase'), ('import', 'Import Purchase')],
        string='Purchase Type',
        required=True,
        default='local',
    )
    mna_vendor_id = fields.Many2one('res.partner', string='Vendor', index=True)
    mna_purchase_order_id = fields.Many2one('purchase.order', string='Purchase Order', index=True)
    mna_purchase_line_id = fields.Many2one('purchase.order.line', string='PO Line', index=True)
    mna_batch_date = fields.Date(string='Batch Date', default=fields.Date.context_today)
    mna_batch_state = fields.Selection(
        selection=[
            ('draft', 'Draft'),
            ('received', 'Received'),
            ('partial', 'Partially Received'),
            ('rejected', 'Rejected'),
            ('cancelled', 'Cancelled'),
            ('depleted', 'Depleted'),
        ],
        string='Batch State',
        default='draft',
        tracking=True,
    )
    mna_qty_received = fields.Float(string='Received Quantity', default=0.0)
    mna_qty_accepted = fields.Float(string='Accepted Quantity', default=0.0)
    mna_qty_rejected = fields.Float(string='Rejected Quantity', default=0.0)
    mna_qty_sold = fields.Float(string='Sold Quantity', default=0.0)
    mna_qty_wasted = fields.Float(string='Wasted Quantity', default=0.0)
    mna_qty_available = fields.Float(string='Available Quantity', compute='_compute_mna_qty_available', store=True)

    _mna_batch_barcode_unique = models.Constraint(
        'unique(mna_batch_barcode)',
        'Batch barcode must be unique.',
    )

    @api.depends('mna_qty_accepted', 'mna_qty_sold', 'mna_qty_wasted')
    def _compute_mna_qty_available(self):
        for lot in self:
            lot.mna_qty_available = lot.mna_qty_accepted - lot.mna_qty_sold - lot.mna_qty_wasted

    @api.constrains('mna_qty_accepted', 'mna_qty_received', 'mna_qty_rejected')
    def _check_quantities(self):
        for lot in self:
            if lot.mna_qty_received and (lot.mna_qty_accepted + lot.mna_qty_rejected) > lot.mna_qty_received + 0.0001:
                raise ValidationError(_('Accepted + rejected cannot exceed received quantity for batch %s.', lot.name))

    @api.model
    def _load_pos_data_fields(self, config):
        fields = super()._load_pos_data_fields(config)
        fields.extend([
            'mna_batch_barcode',
            'mna_purchase_type',
            'mna_vendor_id',
            'mna_batch_date',
            'mna_batch_state',
            'mna_qty_available',
        ])
        return fields

    def action_print_label(self):
        return self.env.ref('mna_batch.action_report_mna_batch_label').report_action(self)
