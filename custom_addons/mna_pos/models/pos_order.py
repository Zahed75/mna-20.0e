from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError
from odoo.tools import float_compare


class PosOrder(models.Model):
    _inherit = 'pos.order'

    mna_exposure_at_sale = fields.Monetary(string='Exposure at Sale', currency_field='currency_id', default=0.0)
    mna_credit_override_id = fields.Many2one('mna.credit.override', string='Credit Override', copy=False)
    mna_is_credit_sale = fields.Boolean(string='Is Credit Sale', compute='_compute_mna_is_credit_sale', store=True)

    @api.depends('payment_ids.payment_method_id')
    def _compute_mna_is_credit_sale(self):
        for order in self:
            order.mna_is_credit_sale = any(
                p.payment_method_id.name and 'credit' in p.payment_method_id.name.lower()
                for p in order.payment_ids
            )

    @api.model
    def _mna_validate_lot(self, lot_id, product_id, quantity, company_id, warehouse_id=None):
        lot = self.env['stock.lot'].browse(lot_id)
        if not lot.exists():
            raise ValidationError(_('Batch not found.'))
        if lot.product_id.id != product_id:
            raise ValidationError(_('Batch %s does not belong to the selected product.', lot.name))
        if lot.company_id.id != company_id:
            raise ValidationError(_('Batch %s belongs to a different company.', lot.name))
        if lot.mna_batch_state in ('cancelled', 'depleted'):
            raise ValidationError(_('Batch %s is cancelled or depleted.', lot.name))
        precision = self.env['decimal.precision'].precision_get('Product Unit')
        if float_compare(quantity, lot.mna_qty_available, precision_digits=precision) > 0:
            raise ValidationError(_('Insufficient available stock for batch %s. Available: %s.', lot.name, lot.mna_qty_available))
        return True

    @api.model
    def _mna_validate_customer_credit(self, partner_id, amount, config_id, override_id=None):
        partner = self.env['res.partner'].browse(partner_id)
        config = self.env['pos.config'].browse(config_id)
        if config.mna_credit_mode == 'disabled':
            return {'blocked': False, 'reason': ''}
        if not partner.mna_is_pos_eligible:
            return {'blocked': True, 'reason': _('Customer is not POS eligible or KYC not approved.')}
        status = partner.mna_get_credit_status(company=config.company_id, additional_amount=amount)
        if status['blocked']:
            if override_id:
                override = self.env['mna.credit.override'].sudo().browse(override_id)
                if override.exists() and override.state == 'approved' and override.amount >= amount:
                    # Only authorized approvers may apply an override.
                    if not self.env.user.has_group('mna_base.group_mna_credit_override'):
                        return {'blocked': True, 'reason': _('Unauthorized cashier: a credit override approver is required.')}
                    return {'blocked': False, 'reason': ''}
            if config.mna_credit_mode == 'manager_approval':
                return {'blocked': True, 'reason': status['reason'] + _(' A manager credit override is required.')}
            return {'blocked': True, 'reason': status['reason']}
        return {'blocked': False, 'reason': ''}

    @api.model
    def _process_order(self, order, existing_order):
        self._mna_validate_pos_ui_order(order)
        return super()._process_order(order, existing_order)

    @api.model
    def _mna_validate_pos_ui_order(self, order):
        config = self.env['pos.config'].browse(order.get('config_id'))
        company_id = order.get('company_id', self.env.company.id)
        partner_id = order.get('partner_id')
        override_id = order.get('mna_credit_override_id')
        amount_total = order.get('amount_total', 0)

        def _command_to_vals(cmd):
            if isinstance(cmd, (list, tuple)):
                if len(cmd) == 3:
                    return cmd[2] or {}
                return None
            return cmd

        # Credit validation
        credit_payment = False
        for payment in order.get('payment_ids', []):
            payment_data = _command_to_vals(payment)
            if not isinstance(payment_data, dict):
                continue
            method_name = (payment_data.get('name') or '').lower()
            if 'credit' in method_name or 'account' in method_name:
                credit_payment = True
                break
        if credit_payment and partner_id and config:
            result = self._mna_validate_customer_credit(partner_id, amount_total, config.id, override_id=override_id)
            if result['blocked']:
                raise ValidationError(result['reason'])

        # Lot validation
        for line in order.get('lines', []):
            line_data = _command_to_vals(line)
            if not isinstance(line_data, dict):
                continue
            lot_id = line_data.get('mna_lot_id')
            product_id = line_data.get('product_id')
            qty = line_data.get('qty', 0)
            if lot_id and product_id:
                self._mna_validate_lot(lot_id, product_id, qty, company_id)
            elif config and config.mna_scan_lot_required:
                product = self.env['product.product'].browse(product_id)
                if product and product.tracking == 'lot':
                    raise ValidationError(_('Batch scan is required for %s.', product.display_name))

    def action_pos_order_invoice(self):
        res = super().action_pos_order_invoice()
        for order in self:
            for line in order.lines.filtered('mna_lot_id'):
                line.mna_lot_id.mna_qty_sold += line.qty
        return res

    def write(self, vals):
        # Track lot consumption for paid orders that do not create an invoice.
        res = super().write(vals)
        if vals.get('state') in ('paid', 'done'):
            for order in self:
                if not order.account_move:
                    for line in order.lines.filtered('mna_lot_id'):
                        line.mna_lot_id.mna_qty_sold += line.qty
        return res
