from odoo import fields, models


class MnaCancelLog(models.Model):
    _name = 'mna.cancel.log'
    _description = 'MNA Cancellation Log'
    _order = 'id desc'
    _inherit = ['mail.thread']

    name = fields.Char(string='Reference', required=True, index=True)
    res_model = fields.Char(string='Source Model', required=True)
    res_id = fields.Integer(string='Source ID', required=True)
    reason_id = fields.Many2one('mna.cancel.reason', string='Reason', required=True)
    reason_note = fields.Text(string='Additional Note')
    cancelled_by = fields.Many2one('res.users', string='Cancelled By', required=True, default=lambda self: self.env.user)
    cancelled_at = fields.Datetime(string='Cancelled At', default=fields.Datetime.now, required=True)
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company, required=True)
