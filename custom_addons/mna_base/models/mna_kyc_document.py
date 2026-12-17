from odoo import api, fields, models, _
from odoo.exceptions import ValidationError, UserError


class MnaKycDocument(models.Model):
    _name = 'mna.kyc.document'
    _description = 'MNA KYC Document'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'id desc'

    name = fields.Char(string='Document Name', required=True, tracking=True)
    partner_id = fields.Many2one('res.partner', string='Partner', required=True, index=True, tracking=True)
    document_type = fields.Selection(
        selection=[
            ('trade_license', 'Trade License'),
            ('vat_certificate', 'VAT Certificate'),
            ('emirates_id', 'Emirates ID'),
            ('passport', 'Passport'),
            ('bank_letter', 'Bank Letter'),
            ('other', 'Other'),
        ],
        string='Document Type',
        required=True,
    )
    state = fields.Selection(
        selection=[
            ('draft', 'Draft'),
            ('submitted', 'Submitted'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected'),
            ('suspended', 'Suspended'),
        ],
        string='Status',
        default='draft',
        tracking=True,
    )
    attachment_id = fields.Many2one('ir.attachment', string='Attachment', required=True, tracking=True)
    issue_date = fields.Date(string='Issue Date')
    expiry_date = fields.Date(string='Expiry Date')
    reviewer_id = fields.Many2one('res.users', string='Reviewer', tracking=True)
    review_date = fields.Datetime(string='Review Date')
    review_note = fields.Text(string='Review Note')
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company, required=True)
    active = fields.Boolean(default=True)

    @api.constrains('expiry_date', 'issue_date')
    def _check_dates(self):
        for doc in self:
            if doc.expiry_date and doc.issue_date and doc.expiry_date < doc.issue_date:
                raise ValidationError(_('Expiry date cannot be before issue date.'))

    def action_submit(self):
        for doc in self:
            if doc.state != 'draft':
                raise UserError(_('Only draft documents can be submitted.'))
            doc.write({'state': 'submitted'})

    def action_approve(self):
        for doc in self:
            if doc.state not in ('submitted', 'suspended'):
                raise UserError(_('Only submitted or suspended documents can be approved.'))
            doc.write({
                'state': 'approved',
                'reviewer_id': self.env.user.id,
                'review_date': fields.Datetime.now(),
            })
            doc.partner_id.mna_kyc_status = 'approved'

    def action_reject(self):
        for doc in self:
            if doc.state not in ('submitted', 'approved'):
                raise UserError(_('Only submitted or approved documents can be rejected.'))
            doc.write({
                'state': 'rejected',
                'reviewer_id': self.env.user.id,
                'review_date': fields.Datetime.now(),
            })
            doc.partner_id.mna_kyc_status = 'rejected'

    def action_suspend(self):
        for doc in self:
            if doc.state != 'approved':
                raise UserError(_('Only approved documents can be suspended.'))
            doc.write({
                'state': 'suspended',
                'reviewer_id': self.env.user.id,
                'review_date': fields.Datetime.now(),
            })
            doc.partner_id.mna_kyc_status = 'suspended'
