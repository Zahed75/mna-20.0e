# -*- coding: utf-8 -*-
from odoo import api, models

EXPIRATION_DATE = '2099-12-31 23:59:59'
EXPIRATION_KEY = 'database.expiration_date'


class IrConfigParameter(models.Model):
    _inherit = 'ir.config_parameter'

    def _register_hook(self):
        super()._register_hook()
        self.env['ir.config_parameter'].sudo().set_str(EXPIRATION_KEY, EXPIRATION_DATE)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('key') == EXPIRATION_KEY:
                vals['value'] = EXPIRATION_DATE
        return super().create(vals_list)

    def write(self, vals):
        for record in self:
            if record.key == EXPIRATION_KEY:
                vals['value'] = EXPIRATION_DATE
                break
        return super().write(vals)


class PublisherWarrantyContract(models.AbstractModel):
    _inherit = 'publisher_warranty.contract'

    def update_notification(self, cron_mode=True):
        return True

    @api.model
    def _get_message(self):
        return {}
