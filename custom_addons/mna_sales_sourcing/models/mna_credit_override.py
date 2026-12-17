from odoo import fields, models, _
from odoo.exceptions import UserError


class MnaCreditOverride(models.Model):
    _name = 'mna.credit.override'
    _description = 'MNA Customer Credit Override'
    _order = 'id desc'
    _inherit = ['mail.thread']

    name = fields.Char(string='Reference', required=True, default=lambda self: self.env['ir.sequence'].next_by_code('mna.credit.override') or _('New'))
    partner_id = fields.Many2one('res.partner', string='Customer', required=True, index=True)
    order_id = fields.Many2one('pos.order', string='POS Order', index=True)
    sale_order_id = fields.Many2one('sale.order', string='Sales Order', index=True)
    requested_by = fields.Many2one('res.users', string='Requested By', required=True, default=lambda self: self.env.user)
    approved_by = fields.Many2one('res.users', string='Approved By', index=True)
    approved_at = fields.Datetime(string='Approved At')
    reason = fields.Text(string='Reason', required=True)
    amount = fields.Monetary(string='Override Amount', currency_field='currency_id', required=True)
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)
    state = fields.Selection(
        [('draft', 'Draft'), ('approved', 'Approved'), ('rejected', 'Rejected')],
        string='Status',
        default='draft',
        tracking=True,
    )
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company, required=True)

    def action_approve(self):
        for rec in self:
            if rec.state != 'draft':
                raise UserError(_('Only draft overrides can be approved.'))
            rec.write({
                'state': 'approved',
                'approved_by': self.env.user.id,
                'approved_at': fields.Datetime.now(),
            })

    def action_reject(self):
        for rec in self:
            if rec.state != 'draft':
                raise UserError(_('Only draft overrides can be rejected.'))
            rec.write({'state': 'rejected'})
