from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestMnaKycWorkflow(TransactionCase):

    def test_kyc_document_lifecycle(self):
        partner = self.env['res.partner'].create({
            'name': 'Demo Customer',
            'customer_rank': 1,
            'mna_kyc_status': 'draft',
        })
        attachment = self.env['ir.attachment'].create({
            'name': 'license.pdf',
            'datas': b'demo',
            'res_model': 'res.partner',
            'res_id': partner.id,
        })
        doc = self.env['mna.kyc.document'].create({
            'name': 'Trade License',
            'partner_id': partner.id,
            'document_type': 'trade_license',
            'attachment_id': attachment.id,
        })
        self.assertEqual(doc.state, 'draft')
        doc.action_submit()
        self.assertEqual(doc.state, 'submitted')
        doc.action_approve()
        self.assertEqual(doc.state, 'approved')
        self.assertEqual(partner.mna_kyc_status, 'approved')
