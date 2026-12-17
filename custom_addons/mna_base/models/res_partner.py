from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ResPartner(models.Model):
    _inherit = 'res.partner'

    mna_vendor_code = fields.Char(string='Vendor Code', copy=False, index=True)
    mna_is_approved_supplier = fields.Boolean(string='Approved Supplier', default=False)
    mna_kyc_status = fields.Selection(
        selection=[
            ('draft', 'Draft'),
            ('submitted', 'Submitted'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected'),
            ('suspended', 'Suspended'),
        ],
        string='KYC Status',
        default='draft',
        tracking=True,
    )
    mna_trade_license_number = fields.Char(string='Trade License Number', copy=False)
    mna_trade_license_expiry = fields.Date(string='Trade License Expiry')
    mna_vat_trn = fields.Char(string='VAT/TRN', copy=False)
    mna_credit_block_stage = fields.Selection(
        selection=[
            ('order', 'Order'),
            ('delivery', 'Delivery'),
            ('invoice', 'Invoice'),
        ],
        string='Credit Block Stage',
        default='order',
    )
    mna_credit_limit = fields.Monetary(string='Credit Limit', currency_field='currency_id', default=0.0)
    mna_credit_exposure = fields.Monetary(
        string='Current Exposure',
        currency_field='currency_id',
        compute='_compute_mna_credit_exposure',
        store=False,
    )
    mna_available_credit = fields.Monetary(
        string='Available Credit',
        currency_field='currency_id',
        compute='_compute_mna_credit_exposure',
        store=False,
    )
    mna_is_pos_eligible = fields.Boolean(
        string='POS Eligible',
        compute='_compute_mna_is_pos_eligible',
        store=False,
    )

    _mna_vendor_code_unique = models.Constraint(
        'unique(mna_vendor_code)',
        'Vendor code must be unique.',
    )

    @api.constrains('mna_vendor_code')
    def _check_vendor_code(self):
        for partner in self:
            if partner.mna_vendor_code and not partner.mna_vendor_code.strip():
                raise ValidationError(_('Vendor code cannot be empty.'))

    @api.depends('mna_credit_limit')
    def _compute_mna_credit_exposure(self):
        # Placeholder: full exposure computed in mna_sales_sourcing to avoid
        # pulling in account/sale dependencies in mna_base.
        for partner in self:
            partner.mna_credit_exposure = 0.0
            partner.mna_available_credit = partner.mna_credit_limit

    @api.depends('mna_kyc_status', 'mna_credit_limit')
    def _compute_mna_is_pos_eligible(self):
        for partner in self:
            partner.mna_is_pos_eligible = partner.mna_kyc_status == 'approved' and partner.customer_rank > 0

    def action_open_kyc_documents(self):
        self.ensure_one()
        return {
            'name': _('KYC Documents'),
            'type': 'ir.actions.act_window',
            'res_model': 'mna.kyc.document',
            'view_mode': 'list,form',
            'domain': [('partner_id', '=', self.id)],
            'context': {'default_partner_id': self.id},
        }

    def action_check_duplicates(self):
        self.ensure_one()
        return {
            'name': _('Duplicate Check'),
            'type': 'ir.actions.act_window',
            'res_model': 'mna.partner.duplicate.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_partner_id': self.id},
        }

    @api.model
    def _load_pos_data_fields(self, config):
        fields = super()._load_pos_data_fields(config) if hasattr(super(), '_load_pos_data_fields') else []
        fields.extend([
            'mna_vendor_code',
            'mna_is_approved_supplier',
            'mna_kyc_status',
            'mna_credit_limit',
            'mna_credit_exposure',
            'mna_available_credit',
            'mna_is_pos_eligible',
        ])
        return fields
