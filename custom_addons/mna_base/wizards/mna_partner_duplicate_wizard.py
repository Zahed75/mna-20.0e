from odoo import api, fields, models


class MnaPartnerDuplicateWizard(models.TransientModel):
    _name = 'mna.partner.duplicate.wizard'
    _description = 'MNA Partner Duplicate Check Wizard'

    partner_id = fields.Many2one('res.partner', string='Partner', required=True)
    match_by_name = fields.Many2many('res.partner', 'mna_dup_name_rel', string='Name Matches')
    match_by_phone = fields.Many2many('res.partner', 'mna_dup_phone_rel', string='Phone Matches')
    match_by_email = fields.Many2many('res.partner', 'mna_dup_email_rel', string='Email Matches')
    match_by_license = fields.Many2many('res.partner', 'mna_dup_license_rel', string='License Matches')

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        active_id = self.env.context.get('default_partner_id') or self.env.context.get('active_id')
        if active_id:
            partner = self.env['res.partner'].browse(active_id)
            res['partner_id'] = partner.id
            res['match_by_name'] = self._search_matches(partner, 'name').ids
            res['match_by_phone'] = self._search_matches(partner, 'phone').ids
            res['match_by_email'] = self._search_matches(partner, 'email').ids
            res['match_by_license'] = self._search_matches(partner, 'mna_trade_license_number').ids
        return res

    def _search_matches(self, partner, field):
        if not partner[field]:
            return self.env['res.partner']
        domain = [
            (field, '=ilike', partner[field]),
            ('id', '!=', partner.id),
            ('active', '=', True),
        ]
        return self.env['res.partner'].search(domain, limit=20)
