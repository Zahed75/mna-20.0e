from odoo.tests import TransactionCase, tagged
from odoo.exceptions import ValidationError


@tagged('post_install', '-at_install')
class TestMnaPosValidation(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.partner = cls.env['res.partner'].create({
            'name': 'Demo POS Customer',
            'customer_rank': 1,
            'mna_kyc_status': 'approved',
            'mna_credit_limit': 1000.0,
        })
        cls.category = cls.env['product.category'].create({'name': 'POS Demo Category'})
        cls.product = cls.env['product.product'].create({
            'name': 'POS Lot Product',
            'type': 'consu',
            'categ_id': cls.category.id,
            'tracking': 'lot',
            'list_price': 10.0,
        })
        cls.lot = cls.env['stock.lot'].create({
            'name': 'POS-LOT-001',
            'product_id': cls.product.id,
            'company_id': cls.company.id,
            'mna_qty_accepted': 50,
            'mna_batch_state': 'received',
        })

    def test_pos_lot_validation_blocks_over_quantity(self):
        with self.assertRaises(ValidationError):
            self.env['pos.order']._mna_validate_lot(
                self.lot.id, self.product.id, 100, self.company.id
            )

    def test_pos_lot_validation_allows_valid_quantity(self):
        self.assertTrue(
            self.env['pos.order']._mna_validate_lot(
                self.lot.id, self.product.id, 10, self.company.id
            )
        )
