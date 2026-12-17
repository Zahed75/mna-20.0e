import io

from odoo import fields, http
from odoo.http import request

try:
    from odoo.http.stream import content_disposition  # Odoo 20
except ImportError:  # Odoo 19
    from odoo.http import content_disposition

try:
    from odoo.modules.db import dump as db_dump  # Odoo 20
except ImportError:  # Odoo 19
    from odoo.service.db import dump_db as db_dump


class VexaDbToolsController(http.Controller):

    @http.route('/vexa_db_tools/backup', type='http', auth='user', methods=['GET'])
    def download_backup(self, **kw):
        if not request.env.user.has_group('base.group_system'):
            return request.redirect('/web')
        stream = io.BytesIO()
        db_dump(request.db, stream)
        stream.seek(0)
        stamp = fields.Datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = '%s_%s.zip' % (request.db, stamp)
        return request.make_response(
            stream.read(),
            headers=[
                ('Content-Type', 'application/zip'),
                ('Content-Disposition', content_disposition(filename)),
            ],
        )
