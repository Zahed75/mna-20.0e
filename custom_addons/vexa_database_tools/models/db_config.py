import glob
import logging
import os

import odoo
from odoo import fields, models

try:
    from odoo.modules.db import dump as db_dump  # Odoo 20
except ImportError:  # Odoo 19
    from odoo.service.db import dump_db as db_dump

_logger = logging.getLogger(__name__)


class VexaDbConfig(models.Model):
    _name = 'vexa.db.config'
    _description = 'Database Tools Configuration'

    db_name = fields.Char(readonly=True, default=lambda self: self.env.cr.dbname)
    odoo_version = fields.Char(readonly=True, default=lambda self: odoo.release.serie)
    last_backup_on = fields.Datetime(readonly=True)
    auto_backup = fields.Boolean(string='Automatic Daily Backup')
    backup_dir = fields.Char(string='Backup Folder', required=True,
                             default='/var/lib/odoo/backups')
    keep_count = fields.Integer(string='Keep Last Backups', default=7)

    def action_download_backup(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_url',
            'url': '/vexa_db_tools/backup',
            'target': 'download',
        }

    def action_backup_now(self):
        self.ensure_one()
        self._run_backup()
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Backup finished',
                'message': 'Backup written to %s' % self.backup_dir,
                'type': 'success',
                'sticky': False,
            },
        }

    def action_backup(self):
        """Cron entry point: only runs when automatic backup is enabled."""
        for rec in self:
            if rec.auto_backup:
                rec._run_backup()

    def _run_backup(self):
        self.ensure_one()
        db_name = self.db_name or self.env.cr.dbname
        os.makedirs(self.backup_dir, exist_ok=True)
        stamp = fields.Datetime.now().strftime('%Y%m%d_%H%M%S')
        path = os.path.join(self.backup_dir, '%s_%s.zip' % (db_name, stamp))
        _logger.info('Database tools: backing up %s to %s', db_name, path)
        with open(path, 'wb') as stream:
            db_dump(db_name, stream)
        # prune old backups, keep the newest N
        backups = sorted(glob.glob(os.path.join(self.backup_dir, '%s_*.zip' % db_name)),
                         reverse=True)
        for old in backups[self.keep_count:]:
            os.remove(old)
            _logger.info('Database tools: removed old backup %s', old)
        self.last_backup_on = fields.Datetime.now()
