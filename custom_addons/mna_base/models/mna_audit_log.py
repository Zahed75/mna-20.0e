from odoo import fields, models


class MnaAuditLog(models.Model):
    _name = 'mna.audit.log'
    _description = 'MNA Sensitive Transaction Audit Log'
    _order = 'id desc'

    name = fields.Char(string='Event', required=True)
    res_model = fields.Char(string='Source Model', required=True, index=True)
    res_id = fields.Integer(string='Source ID', required=True)
    action = fields.Char(string='Action', required=True)
    user_id = fields.Many2one('res.users', string='User', required=True, default=lambda self: self.env.user, index=True)
    timestamp = fields.Datetime(string='Timestamp', default=fields.Datetime.now, required=True)
    old_values = fields.Text(string='Old Values')
    new_values = fields.Text(string='New Values')
    ip_address = fields.Char(string='IP Address')
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company, required=True)

    def log_event(self, name, res_model, res_id, action, old_values=None, new_values=None, ip_address=None):
        return self.create({
            'name': name,
            'res_model': res_model,
            'res_id': res_id,
            'action': action,
            'old_values': old_values or '',
            'new_values': new_values or '',
            'ip_address': ip_address or '',
        })
