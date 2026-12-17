import mimetypes
import re

import requests

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

from .whatsapp_config import GRAPH_API

DEFAULT_MIMETYPES = {
    'document': 'application/pdf',
    'image': 'image/jpeg',
    'video': 'video/mp4',
}


class WhatsAppTemplate(models.Model):
    _name = 'ag.whatsapp.template'
    _description = 'WhatsApp Message Template'
    _order = 'name'

    name = fields.Char(string='Template Name', required=True,
                       help='Lowercase letters, numbers and underscores only, e.g. invoice_ready.')
    wa_template_id = fields.Char(string='Meta Template ID', readonly=True, copy=False)
    status = fields.Char(string='Status', readonly=True, default='DRAFT', copy=False,
                         help='DRAFT until submitted, then the Meta approval status (PENDING, APPROVED...).')
    rejected_reason = fields.Char(string='Rejection Reason', readonly=True, copy=False)
    language = fields.Char(string='Language', required=True, default='en')
    category = fields.Selection([
        ('MARKETING', 'Marketing'),
        ('UTILITY', 'Utility'),
        ('AUTHENTICATION', 'Authentication'),
    ], string='Category', required=True, default='MARKETING')
    header_type = fields.Selection([
        ('none', 'None'),
        ('text', 'Text'),
        ('document', 'Document'),
        ('image', 'Image'),
        ('video', 'Video'),
    ], string='Header', required=True, default='none')
    header_text = fields.Char(string='Header Text')
    header_sample = fields.Binary(string='Header Sample File', attachment=True,
                                  help='Sample file Meta reviews for a document, image or video header.')
    header_sample_name = fields.Char(string='Sample File Name')
    body_text = fields.Text(string='Body', required=True,
                            help='Use {{1}}, {{2}}... for values filled in when sending.')
    body_example = fields.Text(string='Sample Values',
                               help='One sample value per line, one for each {{n}} in the body. '
                                    'Meta requires them for review.')
    footer_text = fields.Char(string='Footer')
    button_ids = fields.One2many('ag.whatsapp.template.button', 'template_id', string='Buttons', copy=True)
    has_unsupported_parts = fields.Boolean(readonly=True, copy=False,
                                           help='Synced from Meta with parts VexaWP cannot edit. '
                                                'Change this template in WhatsApp Manager.')

    _unique_name_language = models.Constraint(
        'unique(name, language)', 'A template with this name and language already exists.')

    @api.constrains('name')
    def _check_name(self):
        for rec in self:
            if not re.fullmatch(r'[a-z0-9_]+', rec.name or ''):
                raise ValidationError(_(
                    'Template names can only use lowercase letters, numbers and underscores.'))

    def unlink(self):
        """Delete submitted templates on Meta too, so a sync does not bring them back."""
        if not self.env.context.get('skip_meta_delete'):
            for rec in self.filtered('wa_template_id'):
                config = rec._get_meta_config()
                response = requests.delete(
                    '%s/%s/message_templates' % (GRAPH_API, config.business_account_id),
                    params={'name': rec.name, 'hsm_id': rec.wa_template_id},
                    headers={'Authorization': 'Bearer %s' % config.access_token},
                    timeout=30,
                )
                config._handle_meta_response(response, _('template deletion'))
        return super().unlink()

    @api.model
    def _get_meta_config(self):
        config = self.env['ag.whatsapp.config'].get_config()
        if not (config.access_token and config.business_account_id):
            raise UserError(_('Fill in the Access Token and WhatsApp Business Account ID first.'))
        return config

    def _prepare_body_component(self):
        self.ensure_one()
        body = (self.body_text or '').strip()
        numbers = [int(n) for n in re.findall(r'\{\{(\d+)\}\}', body)]
        if sorted(set(numbers)) != list(range(1, len(set(numbers)) + 1)):
            raise UserError(_('Number the body variables in order: {{1}}, {{2}}, {{3}}...'))
        if re.match(r'\{\{\d+\}\}', body) or re.search(r'\{\{\d+\}\}$', body):
            raise UserError(_('Meta does not allow the body to start or end with a variable.'))
        component = {'type': 'BODY', 'text': body}
        if numbers:
            samples = [line.strip() for line in (self.body_example or '').splitlines() if line.strip()]
            if len(samples) != len(set(numbers)):
                raise UserError(_(
                    'Add one sample value per line for each variable: %(expected)s expected, %(found)s found.',
                    expected=len(set(numbers)), found=len(samples)))
            component['example'] = {'body_text': [samples]}
        return component

    def _prepare_header_component(self, config):
        self.ensure_one()
        if self.header_type == 'none':
            return None
        if self.header_type == 'text':
            if not self.header_text:
                raise UserError(_('Fill in the Header Text.'))
            if '{{' in self.header_text:
                raise UserError(_('VexaWP does not support variables in the header text.'))
            return {'type': 'HEADER', 'format': 'TEXT', 'text': self.header_text}
        if not self.header_sample:
            raise UserError(_('Add a Header Sample File. Meta reviews it with the template.'))
        return {
            'type': 'HEADER',
            'format': self.header_type.upper(),
            'example': {'header_handle': [self._upload_header_sample(config)]},
        }

    def _upload_header_sample(self, config):
        """Upload the sample through Meta's resumable upload API and return its handle."""
        self.ensure_one()
        if not config.app_id:
            raise UserError(_('Fill in the App ID first.'))
        content = self.header_sample.content
        file_name = self.header_sample_name or 'sample'
        file_type = mimetypes.guess_type(file_name)[0] or DEFAULT_MIMETYPES[self.header_type]
        session = requests.post(
            '%s/%s/uploads' % (GRAPH_API, config.app_id),
            params={'file_name': file_name, 'file_length': len(content), 'file_type': file_type},
            headers={'Authorization': 'Bearer %s' % config.access_token},
            timeout=60,
        )
        session_id = config._handle_meta_response(session, _('sample upload')).get('id')
        upload = requests.post(
            '%s/%s' % (GRAPH_API, session_id),
            headers={'Authorization': 'OAuth %s' % config.access_token, 'file_offset': '0'},
            data=content,
            timeout=120,
        )
        handle = config._handle_meta_response(upload, _('sample upload')).get('h')
        if not handle:
            raise UserError(_('Meta returned no handle for the sample file.'))
        return handle

    def _prepare_components(self, config):
        self.ensure_one()
        components = [self._prepare_body_component()]
        header = self._prepare_header_component(config)
        if header:
            components.insert(0, header)
        if self.footer_text:
            components.append({'type': 'FOOTER', 'text': self.footer_text})
        if self.button_ids:
            components.append({
                'type': 'BUTTONS',
                'buttons': [button._prepare_meta_button() for button in self.button_ids],
            })
        return components

    def action_submit_to_meta(self):
        """Send a new or edited template to Meta for review."""
        config = self._get_meta_config()
        for rec in self:
            if rec.has_unsupported_parts:
                raise UserError(_(
                    'Template %s has parts VexaWP cannot edit. Change it in WhatsApp Manager.', rec.name))
            payload = {'category': rec.category, 'components': rec._prepare_components(config)}
            if rec.wa_template_id:
                url = '%s/%s' % (GRAPH_API, rec.wa_template_id)
            else:
                url = '%s/%s/message_templates' % (GRAPH_API, config.business_account_id)
                payload.update(name=rec.name, language=rec.language)
            response = requests.post(
                url,
                json=payload,
                headers={'Authorization': 'Bearer %s' % config.access_token},
                timeout=60,
            )
            data = config._handle_meta_response(response, _('template submission'))
            rec.write({
                'wa_template_id': data.get('id') or rec.wa_template_id,
                'status': data.get('status') or 'PENDING',
                'category': data.get('category') or rec.category,
                'rejected_reason': False,
            })
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Sent to Meta'),
                'message': _('Use Synchronize to check when the review is finished.'),
                'type': 'success',
                'next': {'type': 'ir.actions.client', 'tag': 'soft_reload'},
            },
        }

    @api.model
    def _prepare_vals_from_meta(self, tpl):
        reason = tpl.get('rejected_reason')
        vals = {
            'name': tpl.get('name', ''),
            'wa_template_id': tpl.get('id'),
            'status': tpl.get('status', ''),
            'language': tpl.get('language') or 'en',
            'category': tpl.get('category') or 'UTILITY',
            'rejected_reason': reason if reason and reason != 'NONE' else False,
            'header_type': 'none',
            'header_text': False,
            'body_text': '',
            'body_example': False,
            'footer_text': False,
            'has_unsupported_parts': False,
        }
        buttons = []
        for component in tpl.get('components', []):
            kind = component.get('type')
            if kind == 'HEADER':
                header_format = (component.get('format') or '').lower()
                if header_format in ('text', 'document', 'image', 'video'):
                    vals['header_type'] = header_format
                    vals['header_text'] = component.get('text') or False
                else:
                    vals['has_unsupported_parts'] = True
            elif kind == 'BODY':
                vals['body_text'] = component.get('text', '')
                samples = (component.get('example') or {}).get('body_text') or [[]]
                vals['body_example'] = '\n'.join(samples[0]) or False
            elif kind == 'FOOTER':
                vals['footer_text'] = component.get('text') or False
            elif kind == 'BUTTONS':
                for button in component.get('buttons', []):
                    if button.get('type') in ('QUICK_REPLY', 'URL', 'PHONE_NUMBER'):
                        buttons.append((0, 0, {
                            'button_type': button['type'],
                            'text': button.get('text'),
                            'url': button.get('url'),
                            'phone_number': button.get('phone_number'),
                        }))
                    else:
                        vals['has_unsupported_parts'] = True
            else:
                vals['has_unsupported_parts'] = True
        vals['button_ids'] = [(5, 0, 0)] + buttons
        return vals

    @api.model
    def _sync_from_meta(self):
        """Pull every template from Meta and return how many were fetched."""
        config = self._get_meta_config()
        url = '%s/%s/message_templates' % (GRAPH_API, config.business_account_id)
        params = {'fields': 'name,status,language,category,components,rejected_reason', 'limit': 100}
        templates = []
        while url:
            response = requests.get(
                url,
                params=params,
                headers={'Authorization': 'Bearer %s' % config.access_token},
                timeout=30,
            )
            data = config._handle_meta_response(response, _('template synchronization'))
            templates += data.get('data', [])
            url = data.get('paging', {}).get('next')
            params = None
        Template = self.sudo()
        existing = {(t.name, t.language): t for t in Template.search([])}
        fetched_ids = set()
        for tpl in templates:
            vals = self._prepare_vals_from_meta(tpl)
            fetched_ids.add(vals['wa_template_id'])
            record = existing.get((vals['name'], vals['language']))
            if record:
                record.write(vals)
            else:
                Template.create(vals)
        # Deleted in WhatsApp Manager: drop the local copy, keep unsubmitted drafts.
        Template.search([('wa_template_id', '!=', False)]).filtered(
            lambda t: t.wa_template_id not in fetched_ids
        ).with_context(skip_meta_delete=True).unlink()
        return len(templates)

    @api.model
    def action_sync_from_meta(self):
        count = self._sync_from_meta()
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Templates synchronized'),
                'message': _('%s templates fetched from Meta.', count),
                'type': 'success',
                'next': {'type': 'ir.actions.client', 'tag': 'soft_reload'},
            },
        }


class WhatsAppTemplateButton(models.Model):
    _name = 'ag.whatsapp.template.button'
    _description = 'WhatsApp Template Button'
    _order = 'sequence, id'

    template_id = fields.Many2one('ag.whatsapp.template', required=True, ondelete='cascade', index=True)
    sequence = fields.Integer(default=10)
    button_type = fields.Selection([
        ('QUICK_REPLY', 'Quick Reply'),
        ('URL', 'Website Link'),
        ('PHONE_NUMBER', 'Phone Call'),
    ], string='Type', required=True, default='QUICK_REPLY')
    text = fields.Char(string='Button Text', required=True)
    url = fields.Char(string='Link')
    phone_number = fields.Char(string='Phone Number', help='With country code, e.g. +8801958561087.')

    def _prepare_meta_button(self):
        self.ensure_one()
        button = {'type': self.button_type, 'text': self.text}
        if self.button_type == 'URL':
            if not self.url:
                raise UserError(_('Add the link for button "%s".', self.text))
            button['url'] = self.url
        elif self.button_type == 'PHONE_NUMBER':
            if not self.phone_number:
                raise UserError(_('Add the phone number for button "%s".', self.text))
            button['phone_number'] = self.phone_number
        return button
