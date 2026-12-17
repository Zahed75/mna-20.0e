from odoo import fields, models


class PosConfig(models.Model):
    _inherit = 'pos.config'

    mna_scan_lot_required = fields.Boolean(string='Batch Scan Required', default=True)
    mna_block_depleted = fields.Boolean(string='Block Depleted Batches', default=True)
    mna_require_approved_customer = fields.Boolean(string='Require Approved Customer for Credit', default=True)
    mna_credit_mode = fields.Selection(
        [('disabled', 'Disabled'), ('enabled', 'Enabled'), ('manager_approval', 'Manager Approval Required')],
        string='Credit Sale Mode',
        default='manager_approval',
        required=True,
    )
