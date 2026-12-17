from . import models
from . import controllers


def post_init_hook(env):
    """Grant system admins full access to the config model.

    Odoo 20 renamed ``ir.model.access`` to ``ir.access`` with a different
    schema, so the access rule is created here instead of a CSV file; this
    keeps the module installable on both Odoo 19 and 20.
    """
    Access = env.get('ir.access') or env.get('ir.model.access')
    Model = env['ir.model'].sudo().search([('model', '=', 'vexa.db.config')])
    if not Access or not Model:
        return
    group = env.ref('base.group_system')
    vals = {
        'name': 'vexa.db.config: system admin access',
        'model_id': Model.id,
        'group_id': group.id,
    }
    if Access._name == 'ir.access':
        vals['operation'] = 'crud'
    else:
        vals.update(perm_read=True, perm_write=True, perm_create=True, perm_unlink=True)
    if not Access.search([('model_id', '=', Model.id), ('group_id', '=', group.id)]):
        Access.create(vals)
