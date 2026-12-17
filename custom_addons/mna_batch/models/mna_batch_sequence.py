from odoo import api, fields, models, _
from odoo.exceptions import UserError


class MnaBatchSequence(models.Model):
    _name = 'mna.batch.sequence'
    _description = 'MNA Batch Sequence Allocation'
    _order = 'id desc'

    name = fields.Char(string='Batch Number', required=True, index=True, copy=False)
    purchase_type = fields.Selection(
        [('local', 'Local'), ('import', 'Import')],
        string='Purchase Type',
        required=True,
    )
    vendor_code = fields.Char(string='Vendor Code', required=True, index=True)
    batch_date = fields.Date(string='Batch Date', required=True)
    sequence = fields.Integer(string='Sequence', required=True)
    purchase_order_id = fields.Many2one('purchase.order', string='Purchase Order', index=True)
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company, required=True)

    _mna_batch_sequence_unique = models.Constraint(
        'unique(name, company_id)',
        'Batch sequence must be unique per company.',
    )

    @api.model
    def allocate(self, purchase_type, vendor_code, batch_date, purchase_order_id=None, company_id=None):
        company_id = company_id or self.env.company.id
        prefix = 'LP' if purchase_type == 'local' else 'IP'
        date_str = fields.Date.from_string(batch_date).strftime('%d%m%y')
        base_name = f"{prefix}-{vendor_code}-{date_str}"

        # Lock rows matching this prefix to avoid duplicate allocation under concurrency.
        existing = self.search([
            ('name', '=like', base_name + '-%'),
            ('company_id', '=', company_id),
        ], order='sequence desc', limit=1)
        existing.lock_for_update()

        next_seq = (existing.sequence + 1) if existing else 1
        name = f"{base_name}-{next_seq:03d}"

        # Double-check uniqueness (defensive).
        if self.search_count([('name', '=', name), ('company_id', '=', company_id)]):
            raise UserError(_('Batch sequence collision for %s. Retry the operation.', name))

        return self.create({
            'name': name,
            'purchase_type': purchase_type,
            'vendor_code': vendor_code,
            'batch_date': batch_date,
            'sequence': next_seq,
            'purchase_order_id': purchase_order_id,
            'company_id': company_id,
        })
