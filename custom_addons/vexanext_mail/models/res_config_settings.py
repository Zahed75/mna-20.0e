from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    vexanext_smtp_user = fields.Char(
        string='Gmail Address',
        config_parameter='vexanext_mail.smtp_user',
        default='vexanext@gmail.com',
        help='Gmail account used to send all outgoing mail.',
    )
    vexanext_smtp_password = fields.Char(
        string='Gmail App Password',
        config_parameter='vexanext_mail.smtp_password',
        help='16-character Google app password. Requires 2-Step Verification on the Google account.',
    )

    def set_values(self):
        super().set_values()
        server = self.env.ref('vexanext_mail.gmail_outgoing_server', raise_if_not_found=False)
        if server:
            vals = {}
            if self.vexanext_smtp_user:
                vals['smtp_user'] = self.vexanext_smtp_user
            if self.vexanext_smtp_password:
                vals['smtp_pass'] = self.vexanext_smtp_password
            if vals:
                server.sudo().write(vals)
