#!/usr/bin/env python3
"""
MNA Odoo 20 demo dataset seeder.
Run inside the Odoo container against a demo database:

  docker compose -f docker-compose.production.yml exec odoo python3 scripts/seed_demo.py -d mna_demo

This script is idempotent by external ID lookup. It will not duplicate records
if run multiple times against the same database.
"""
import argparse
import logging
import sys

sys.path.insert(0, '/opt/odoo')

import odoo
from odoo import SUPERUSER_ID, api

logging.basicConfig(level=logging.INFO)
_logger = logging.getLogger(__name__)

DEMO_EXTERNAL_PREFIX = 'mna_demo'


def get_or_create(env, model, xml_id, vals):
    record = env.ref(f'{DEMO_EXTERNAL_PREFIX}.{xml_id}', raise_if_not_found=False)
    if record:
        _logger.info('Existing: %s', xml_id)
        return record
    record = env[model].create(vals)
    env['ir.model.data'].create({
        'name': xml_id,
        'model': model,
        'res_id': record.id,
        'module': DEMO_EXTERNAL_PREFIX,
        'noupdate': False,
    })
    _logger.info('Created: %s', xml_id)
    return record


def seed(env):
    company = env.company
    # Configure company for UAE demo
    aed = env.ref('base.AED', raise_if_not_found=False)
    if aed and company.currency_id != aed:
        company.currency_id = aed
        _logger.info('Set company currency to AED')
    company.country_id = env.ref('base.ae').id
    company.tz = 'Asia/Dubai'
    if not company.name or company.name == 'My Company':
        company.name = 'MNA Trading LLC'

    uom_kg = env.ref('uom.product_uom_kgm', raise_if_not_found=False)
    uom_unit = env.ref('uom.product_uom_unit', raise_if_not_found=False)

    # Suppliers
    local_supplier = get_or_create(env, 'res.partner', 'supplier_local_fresh', {
        'name': 'Local Fresh Produce LLC',
        'is_company': True,
        'supplier_rank': 1,
        'mna_vendor_code': 'LOC001',
        'mna_is_approved_supplier': True,
        'mna_kyc_status': 'approved',
        'street': 'Al Aweer Market, Dubai',
        'country_id': env.ref('base.ae').id,
    })

    import_supplier = get_or_create(env, 'res.partner', 'supplier_import_global', {
        'name': 'Global Produce Imports FZ-LLC',
        'is_company': True,
        'supplier_rank': 1,
        'mna_vendor_code': 'IMP001',
        'mna_is_approved_supplier': True,
        'mna_kyc_status': 'approved',
        'street': 'JAFZA, Dubai',
        'country_id': env.ref('base.ae').id,
    })

    # Customers
    approved_customer = get_or_create(env, 'res.partner', 'customer_wholesale_green', {
        'name': 'Green Mart Wholesale',
        'is_company': True,
        'customer_rank': 1,
        'mna_kyc_status': 'approved',
        'mna_credit_limit': 50000.0,
        'mna_credit_block_stage': 'order',
        'street': 'Deira, Dubai',
        'country_id': env.ref('base.ae').id,
    })

    restricted_customer = get_or_create(env, 'res.partner', 'customer_restricted_credit', {
        'name': 'Small Café (Restricted Credit)',
        'is_company': True,
        'customer_rank': 1,
        'mna_kyc_status': 'approved',
        'mna_credit_limit': 100.0,
        'mna_credit_block_stage': 'order',
        'street': 'Al Quoz, Dubai',
        'country_id': env.ref('base.ae').id,
    })

    # Product category
    category = get_or_create(env, 'product.category', 'category_fresh_produce', {
        'name': 'Fresh Produce',
    })

    # Products
    products = [
        ('demo_tomatoes', 'Fresh Tomatoes', 4.5, 'kg'),
        ('demo_potatoes', 'Potatoes', 3.0, 'kg'),
        ('demo_onions', 'Red Onions', 3.5, 'kg'),
        ('demo_apples', 'Green Apples', 6.0, 'kg'),
        ('demo_bananas', 'Bananas', 5.0, 'kg'),
        ('demo_oranges', 'Oranges', 4.0, 'kg'),
        ('demo_cucumbers', 'Cucumbers', 3.5, 'kg'),
        ('demo_carrots', 'Carrots', 2.5, 'kg'),
    ]

    pos_categ = get_or_create(env, 'pos.category', 'pos_categ_fresh_produce', {
        'name': 'Fresh Produce',
    })

    product_records = {}
    for xml_id, name, price, uom_key in products:
        uom = uom_kg if uom_key == 'kg' else uom_unit
        product = get_or_create(env, 'product.product', xml_id, {
            'name': name,
            'type': 'consu',
            'categ_id': category.id,
            'tracking': 'lot',
            'list_price': price,
            'uom_id': uom.id,
            'purchase_ok': True,
            'sale_ok': True,
            'available_in_pos': True,
            'pos_categ_ids': [(6, 0, [pos_categ.id])],
        })
        product_records[xml_id] = product

    # Warehouses / locations are already created by default; use the main WH.
    warehouse = env['stock.warehouse'].search([('company_id', '=', company.id)], limit=1)

    # Purchase Orders
    po_local = get_or_create(env, 'purchase.order', 'po_local_demo', {
        'partner_id': local_supplier.id,
        'mna_purchase_type': 'local',
        'order_line': [
            (0, 0, {
                'product_id': product_records['demo_tomatoes'].id,
                'product_qty': 100,
                'price_unit': 2.0,
            }),
            (0, 0, {
                'product_id': product_records['demo_potatoes'].id,
                'product_qty': 200,
                'price_unit': 1.5,
            }),
        ],
    })

    po_import = get_or_create(env, 'purchase.order', 'po_import_demo', {
        'partner_id': import_supplier.id,
        'mna_purchase_type': 'import',
        'order_line': [
            (0, 0, {
                'product_id': product_records['demo_apples'].id,
                'product_qty': 150,
                'price_unit': 3.0,
            }),
        ],
    })

    # Confirm POs to trigger batch generation
    for po in (po_local, po_import):
        if po.state in ('draft', 'sent'):
            po.button_confirm()
            _logger.info('Confirmed PO %s', po.name)

    # Validate incoming pickings to simulate GRN
    for po in (po_local, po_import):
        for picking in po.picking_ids.filtered(lambda p: p.picking_type_id.code == 'incoming' and p.state not in ('done', 'cancel')):
            for move in picking.move_ids:
                move.quantity = move.product_uom_qty
                move.picked = True
            for line in picking.move_line_ids:
                if not line.lot_id and line.product_id.tracking == 'lot':
                    po_line = po.order_line.filtered(lambda l: l.product_id == line.product_id)[:1]
                    line.lot_id = po_line.mna_lot_id
            picking.button_validate()
            _logger.info('Validated GRN %s', picking.name)

    # POS config and payment methods
    default_pricelist = env['product.pricelist'].search([
        ('company_id', 'in', [company.id, False]),
        ('currency_id', '=', company.currency_id.id),
    ], limit=1)
    if not default_pricelist:
        default_pricelist = env['product.pricelist'].create({
            'name': 'MNA Default Pricelist',
            'currency_id': company.currency_id.id,
            'company_id': company.id,
        })
        _logger.info('Created default pricelist')

    pos_config = env['pos.config'].search([('company_id', '=', company.id)], limit=1)
    if not pos_config:
        pos_config = env['pos.config'].create({
            'name': 'MNA Wholesale Counter',
            'company_id': company.id,
            'pricelist_id': default_pricelist.id,
            'available_pricelist_ids': [(6, 0, [default_pricelist.id])],
        })
        _logger.info('Created POS config %s', pos_config.name)
    if pos_config:
        pos_config.mna_scan_lot_required = True
        pos_config.mna_block_depleted = True
        pos_config.mna_require_approved_customer = True
        pos_config.mna_credit_mode = 'manager_approval'
        pos_config.available_pricelist_ids = [(6, 0, [pos_config.pricelist_id.id])]

        # Add a credit payment method if not present
        credit_method = env['pos.payment.method'].search([
            ('name', 'ilike', 'Credit'),
            ('company_id', '=', company.id),
        ], limit=1)
        if not credit_method:
            receivable_account = env['account.account'].search([
                ('account_type', '=', 'asset_receivable'),
            ], limit=1)
            credit_method = env['pos.payment.method'].create({
                'name': 'Credit',
                'type': 'pay_later',
                'receivable_account_id': receivable_account.id if receivable_account else False,
                'company_id': company.id,
            })
            _logger.info('Created Credit payment method')
        if credit_method not in pos_config.payment_method_ids:
            pos_config.payment_method_ids = [(4, credit_method.id)]
        _logger.info('Configured POS config %s', pos_config.name)

    # Open a POS session for demo
    if pos_config and not pos_config.current_session_id:
        session = env['pos.session'].create({
            'config_id': pos_config.id,
            'user_id': env.ref('base.user_admin').id,
        })
        session.set_opening_control(0, '')
        _logger.info('Opened POS session %s', session.name)

    _logger.info('Demo seed complete.')
    return {
        'suppliers': [local_supplier.id, import_supplier.id],
        'customers': [approved_customer.id, restricted_customer.id],
        'products': [p.id for p in product_records.values()],
        'purchase_orders': [po_local.id, po_import.id],
    }


def main():
    parser = argparse.ArgumentParser(description='Seed MNA demo data')
    parser.add_argument('-d', '--database', required=True, help='Odoo database name')
    parser.add_argument('-c', '--config', default='/etc/odoo/odoo.conf', help='Odoo config file')
    args = parser.parse_args()

    odoo.tools.config.parse_config(['-c', args.config, '-d', args.database])
    registry = odoo.modules.registry.Registry.new(args.database)
    with registry.cursor() as cr:
        env = api.Environment(cr, SUPERUSER_ID, {})
        try:
            seed(env)
            cr.commit()
        except Exception as e:
            cr.rollback()
            _logger.exception('Demo seed failed: %s', e)
            raise


if __name__ == '__main__':
    main()
