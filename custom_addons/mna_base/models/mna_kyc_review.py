from odoo import fields, models


class MnaKycReview(models.Model):
    _name = 'mna.kyc.review'
    _description = 'MNA KYC Review History'
    _order = 'id desc'

    document_id = fields.Many2one('mna.kyc.document', string='Document', required=True, index=True, ondelete='cascade')
    partner_id = fields.Many2one('res.partner', string='Partner', related='document_id.partner_id', store=True, index=True)
    previous_state = fields.Char(string='Previous State', required=True)
    new_state = fields.Char(string='New State', required=True)
    reviewer_id = fields.Many2one('res.users', string='Reviewer', required=True, default=lambda self: self.env.user)
    review_date = fields.Datetime(string='Review Date', default=fields.Datetime.now, required=True)
    note = fields.Text(string='Note')
    company_id = fields.Many2one('res.company', string='Company', related='document_id.company_id', store=True)
