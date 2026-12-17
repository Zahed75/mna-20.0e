from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestMnaBatchGeneration(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.partner = cls.env['res.partner'].create({
            'name': 'Demo Supplier',
            'supplier_rank': 1,
            'mna_vendor_code': 'SUPP001',
            'mna_is_approved_supplier': True,
        })
        cls.category = cls.env['product.category'].create({'name': 'Demo Category'})
        cls.product = cls.env['product.product'].create({
            'name': 'Demo Lot Product',
            'type': 'consu',
            'categ_id': cls.category.id,
            'tracking': 'lot',
            'list_price': 10.0,
        })
        cls.uom_unit = cls.env.ref('uom.product_uom_unit')

    def test_po_confirmation_generates_batch(self):
        po = self.env['purchase.order'].create({
            'partner_id': self.partner.id,
            'mna_purchase_type': 'local',
            'order_line': [
                (0, 0, {
                    'product_id': self.product.id,
                    'product_qty': 100,
                    'price_unit': 5.0,
                }),
            ],
        })
        po.button_confirm()
        self.assertTrue(po.order_line.mna_lot_id, 'A lot should be generated for a tracked product PO line.')
        lot = po.order_line.mna_lot_id
        self.assertTrue(lot.name.startswith('LP-SUPP001-'))
        self.assertEqual(lot.mna_purchase_type, 'local')
        self.assertEqual(lot.mna_vendor_id, self.partner)

    def test_batch_sequence_uniqueness(self):
        seq_model = self.env['mna.batch.sequence']
        seq1 = seq_model.allocate('local', 'SUPP001', '2026-12-17')
        seq2 = seq_model.allocate('local', 'SUPP001', '2026-12-17')
        self.assertNotEqual(seq1.name, seq2.name)
        self.assertIn('-001', seq1.name)
        self.assertIn('-002', seq2.name)

    def test_lot_available_quantity(self):
        lot = self.env['stock.lot'].create({
            'name': 'TEST-LOT-001',
            'product_id': self.product.id,
            'company_id': self.company.id,
            'mna_qty_accepted': 100,
            'mna_qty_sold': 30,
            'mna_qty_wasted': 5,
        })
        self.assertEqual(lot.mna_qty_available, 65)
