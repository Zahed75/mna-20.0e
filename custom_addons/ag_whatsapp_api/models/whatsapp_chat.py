from markupsafe import Markup

from odoo import _, api, fields, models
from odoo.addons.whatsapp.tools import phone_validation as wa_phone_validation
from odoo.exceptions import UserError
from odoo.tools import plaintext2html

SHAREABLE_IMAGE_TYPES = ('image/jpeg', 'image/png')
PRODUCT_OFFER_TEMPLATE = 'product_offer'
PRICE_ON_REQUEST = 'Price on Request'
WEBSITE_URL = 'https://vexanext.com/'


class WhatsAppMessage(models.Model):
    _inherit = 'whatsapp.message'

    def _get_opt_out_message(self):
        """Treat the Stop promotions button of the marketing templates as an opt-out."""
        return super()._get_opt_out_message() + ['stoppromotions']


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    wa_catalog_ready = fields.Boolean(
        string='WhatsApp Catalog Ready', copy=False,
        help='Checked once the name, description, price, page and image are verified.')
    wa_page_path = fields.Char(
        string='Website Page', help='Path on vexanext.com, for example vexapos/')
    wa_price_label = fields.Char(
        string='WhatsApp Price', help='Price as published on the website, for example From BDT 1,50,000.')
    wa_quote_required = fields.Boolean(
        string='Quote Required',
        help='The price is agreed per customer. Quotations cannot be sent or confirmed with this product at 0.')


class WhatsAppComposer(models.TransientModel):
    _inherit = 'whatsapp.composer'

    @api.model
    def default_get(self, fields):
        """Bulk Send starts with no template, so the sender has to choose one."""
        result = super().default_get(fields)
        if self.env.context.get('ag_pick_template'):
            result.pop('wa_template_id', None)
        return result

    def action_send_whatsapp_template(self):
        self.ensure_one()
        if self.wa_template_id.template_name == PRODUCT_OFFER_TEMPLATE and not self.attachment_id:
            raise UserError(_('Send the product offer with Actions > Send Product Offer, '
                              'so the message carries the image of the product.'))
        return super().action_send_whatsapp_template()


class DiscussChannel(models.Model):
    _inherit = 'discuss.channel'

    def execute_command_product_offer(self, body='', **kwargs):
        """Run /product-offer in a WhatsApp chat and show the outcome to the sender only."""
        self.ensure_one()
        query = ' '.join(body.split()[1:])
        reply = self.env['ag.whatsapp.product.share']._run_product_offer(self, query)
        self.env.user._bus_send_transient_message(self, reply)


class WhatsAppProductShare(models.TransientModel):
    _name = 'ag.whatsapp.product.share'
    _description = 'Share Products on WhatsApp'

    def _default_active_records(self, model):
        context = self.env.context
        return context.get('active_ids', []) if context.get('active_model') == model else []

    product_ids = fields.Many2many('product.template', string='Products', required=True,
                                   default=lambda self: self._default_active_records('product.template'))
    partner_ids = fields.Many2many('res.partner', string='Send To', required=True,
                                   default=lambda self: self._default_active_records('res.partner'),
                                   domain="[('phone', '!=', False)]")
    note = fields.Text(string='Message', help='Optional text added above the products in open chats.')
    wa_template_id = fields.Many2one('whatsapp.template', string='Template Outside 24 Hours',
                                     compute='_compute_wa_template_id')
    wa_template_status = fields.Selection(related='wa_template_id.status', string='Template Status')

    def _compute_wa_template_id(self):
        template = self._product_offer_template()
        self.wa_template_id = template

    @api.model
    def _product_offer_template(self):
        return self.env['whatsapp.template'].search(
            [('template_name', '=', PRODUCT_OFFER_TEMPLATE), ('model', '=', 'res.partner')], limit=1)

    @api.model
    def _product_price(self, product):
        if product.wa_price_label:
            return product.wa_price_label
        if product.wa_quote_required or not product.list_price:
            return PRICE_ON_REQUEST
        return product.currency_id.format(product.list_price)

    @api.model
    def _product_text(self, product, note=''):
        lines = [note] if note else []
        lines.append(product.name)
        lines.append(self._product_price(product))
        if product.description_sale:
            lines.append(product.description_sale)
        if product.wa_page_path:
            lines.append(WEBSITE_URL + product.wa_page_path)
        return '\n'.join(lines)

    def _product_attachment(self, product, res_model, res_id):
        image = product.image_1920
        if not image or image.mimetype not in SHAREABLE_IMAGE_TYPES:
            return self.env['ir.attachment']
        return self.env['ir.attachment'].create({
            'name': '%s.%s' % (product.name, image.mimetype.split('/')[1]),
            'raw': image.content,
            'res_model': res_model,
            'res_id': res_id,
        })

    @api.model
    def _template_values(self, product):
        """Return the template parameters, as WhatsApp rejects line breaks inside them."""
        price = self._product_price(product)
        return {
            'free_text_1': ' '.join(product.name.split()),
            'free_text_2': ' '.join((product.description_sale or '').split()),
            # The template body already says "Price:"
            'free_text_3': 'On request' if price == PRICE_ON_REQUEST else price,
            'button_dynamic_url_1': product.wa_page_path,
        }

    @api.model
    def _opted_out(self, account, number):
        """Return whether this number asked to stop promotions or is blocked."""
        formatted = wa_phone_validation.wa_phone_format_for_blacklist(number)
        return bool(formatted) and bool(
            self.env['phone.blacklist'].sudo().search_count([('number', '=', formatted)])
            or self.env['whatsapp.blocklist'].sudo().search_count(
                [('wa_account_id', '=', account.id), ('number', '=', formatted)]))

    @api.model
    def _is_template_ready(self, product):
        return (product.wa_catalog_ready and product.wa_page_path and product.description_sale
                and product.image_1920.mimetype in SHAREABLE_IMAGE_TYPES)

    def _post_in_chat(self, channel, product, note=''):
        attachment = self._product_attachment(product, 'discuss.channel', channel.id)
        return channel.message_post(
            body=plaintext2html(self._product_text(product, note)),
            attachment_ids=attachment.ids,
            message_type='whatsapp_message',
            subtype_xmlid='mail.mt_comment',
        )

    def _send_template(self, template, partners, product, phone=False):
        attachment = self._product_attachment(product, 'product.template', product.id)
        composer = self.env['whatsapp.composer'].with_context(
            active_model='res.partner', active_ids=partners.ids,
        ).create({
            'res_model': 'res.partner',
            'res_ids': str(partners.ids),
            'batch_mode': len(partners) > 1,
            'wa_template_id': template.id,
            'attachment_id': attachment.id,
            **({'phone': phone} if phone else {}),
            **self._template_values(product),
        })
        return composer.action_send_whatsapp_template()

    @api.model
    def _product_keyword(self, product):
        """Return the shortest word that finds this product with /product-offer."""
        first, separator, _rest = product.name.partition(':')
        if separator and ' ' not in first:
            return first.lower()
        return product.default_code.removeprefix('VX-').lower() if product.default_code else str(product.id)

    @api.model
    def _find_catalog_products(self, query):
        products = self.env['product.template'].search(
            [('wa_catalog_ready', '=', True), ('sale_ok', '=', True)], order='categ_id, default_code')
        if not query:
            return products
        query = query.lower()
        exact = products.filtered(lambda p: self._product_keyword(p) == query or (p.default_code or '').lower() == query)
        if exact:
            return exact
        words = query.split()
        return products.filtered(lambda p: all(
            word in ' '.join([p.name, p.default_code or '', p.wa_page_path or '', p.categ_id.name or '']).lower()
            for word in words))

    @api.model
    def _product_list_html(self, products):
        return Markup('<br>').join(
            Markup('<b>%s</b>: %s (%s)') % (self._product_keyword(p), p.name, self._product_price(p))
            for p in products)

    @api.model
    def _offer_in_channel(self, channel, product):
        """Send one product in this chat and return what happened, never sending to an opted-out contact."""
        account = channel.wa_account_id
        number = channel.whatsapp_number
        contact = channel.whatsapp_partner_id
        name = contact.name or number
        if channel.whatsapp_channel_blocked or self._opted_out(account, number):
            return Markup(_('Not sent: %(name)s opted out of promotions. They can receive offers again after messaging you.')) % {'name': name}
        if channel.whatsapp_channel_active:
            messages = self._post_in_chat(channel, product).wa_message_ids
            how = _('in this chat')
        else:
            template = self._product_offer_template()
            if template.status != 'approved':
                return Markup(_('Not sent: the 24-hour window is closed and the product offer template is not approved.'))
            if not self._is_template_ready(product):
                return Markup(_('Not sent: %(product)s is not ready to send as a template.')) % {'product': product.name}
            messages = self._send_template(template, contact, product, phone='+%s' % number)
            how = _('as the approved template, because the 24-hour window is closed')
        failed = messages.filtered(lambda message: message.state in ('error', 'bounced', 'cancel'))
        if failed or not messages:
            reason = failed[:1].failure_reason or failed[:1].failure_type or _('no message was created')
            return Markup(_('Not sent: %(product)s to %(name)s failed (%(reason)s).')) % {
                'product': product.name, 'name': name, 'reason': reason}
        return Markup(_('Sent %(product)s to %(name)s %(how)s.')) % {'product': product.name, 'name': name, 'how': how}

    @api.model
    def _run_product_offer(self, channel, query):
        if channel.channel_type != 'whatsapp':
            return Markup(_('/product-offer only works in WhatsApp chats.'))
        products = self._find_catalog_products(query)
        if not query:
            return Markup(_('Type /product-offer and a product, for example /product-offer vexapos:')) \
                + Markup('<br>') + self._product_list_html(products)
        if not products:
            return Markup(_('No catalog product matches "%(query)s". Type /product-offer to see the list.')) % {'query': query}
        if len(products) > 1:
            return Markup(_('Several products match "%(query)s". Nothing was sent. Choose one:')) % {'query': query} \
                + Markup('<br>') + self._product_list_html(products)
        return self._offer_in_channel(channel, products)

    def action_send(self):
        """Send the products in each contact's open chat, or as the approved template.

        WhatsApp only allows free messages within 24 hours of the customer's last
        message. Other contacts get the product offer template once Meta approved it
        and are otherwise reported as not sent. Contacts who opted out get nothing.
        """
        self.ensure_one()
        account = self.env['whatsapp.account'].search([], limit=1)
        if not account:
            raise UserError(_('Connect Odoo Chat first in VexaWP > Configuration.'))
        sent, opted_out, outside_window = [], [], self.env['res.partner']
        for partner in self.partner_ids:
            number = account._format_incoming_from_number(partner.phone)
            if self._opted_out(account, number or partner.phone_sanitized):
                opted_out.append(partner.name)
                continue
            channel = account._find_active_channel(number) if number else None
            if not channel or not channel.whatsapp_channel_active:
                outside_window |= partner
                continue
            for product in self.product_ids:
                self._post_in_chat(channel, product, self.note)
            sent.append(partner.name)

        skipped, unready, queued = outside_window, self.env['product.template'], []
        template = self.wa_template_id
        if outside_window and template.status == 'approved':
            ready = self.product_ids.filtered(self._is_template_ready)
            unready = self.product_ids - ready
            if ready:
                for product in ready:
                    self._send_template(template, outside_window, product)
                queued = outside_window.mapped('name')
                skipped = self.env['res.partner']

        message = _('Sent to: %s.', ', '.join(sent)) if sent else ''
        if queued:
            message += ' ' + _('Sending the template to: %s.', ', '.join(queued))
        message = message.strip() or _('Nothing was sent.')
        if opted_out:
            message += ' ' + _('Not sent to %s: opted out of promotions.', ', '.join(opted_out))
        if skipped:
            message += ' ' + _(
                'Not sent to %s: no message from them in the last 24 hours and the product offer '
                'template is not available for these products.', ', '.join(skipped.mapped('name')))
        if unready:
            message += ' ' + _(
                'Not sent as a template: %s is not catalog ready.', ', '.join(unready.mapped('name')))
        warn = skipped or unready or opted_out
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Products on WhatsApp'),
                'message': message,
                'type': 'warning' if warn else 'success',
                'sticky': bool(warn),
                'next': {'type': 'ir.actions.act_window_close'},
            },
        }
