from odoo import api, fields, models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    @api.depends('mna_credit_limit')
    def _compute_mna_credit_exposure(self):
        # Simplified exposure for demo: placeholder. Full implementation would sum
        # posted AR, confirmed uninvoiced SOs, and unsettled credit POS.
        for partner in self:
            partner.mna_credit_exposure = 0.0
            partner.mna_available_credit = partner.mna_credit_limit
