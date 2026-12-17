from odoo import fields, models


class MnaCancelReason(models.Model):
    _name = 'mna.cancel.reason'
    _description = 'MNA Cancellation Reason'
    _order = 'name'

    name = fields.Char(string='Reason', required=True)
    active = fields.Boolean(default=True)
    applies_to = fields.Selection(
        selection=[
            ('sale', 'Sales'),
            ('purchase', 'Purchase'),
            ('pos', 'POS'),
            ('inventory', 'Inventory'),
            ('all', 'All'),
        ],
        string='Applies To',
        default='all',
        required=True,
    )
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company, required=True)
