# Test overdue invoice blocking
partner = env['res.partner'].search([('name', 'ilike', 'Small Café')], limit=1)
company = env.company
config = env['pos.config'].search([('name', 'ilike', 'MNA Wholesale')], limit=1)
product = env['product.product'].search([('name', 'ilike', 'Fresh Tomatoes')], limit=1)

# Create an invoice with due date in the past
invoice = env['account.move'].create({
    'move_type': 'out_invoice',
    'partner_id': partner.id,
    'invoice_date': '2026-01-01',
    'invoice_date_due': '2026-01-02',
    'invoice_line_ids': [(0, 0, {
        'product_id': product.id,
        'quantity': 1,
        'price_unit': 50.0,
    })],
})
invoice.action_post()
print(f"Created overdue invoice {invoice.name} due {invoice.invoice_date_due}")

# Check status
status = partner.mna_get_credit_status(company=company, additional_amount=10.0)
print(f"Overdue invoice status: blocked={status['blocked']}, reason={status['reason']}")

# Also test POS validation
result = env['pos.order']._mna_validate_customer_credit(partner.id, 10.0, config.id)
print(f"POS validation with overdue: blocked={result['blocked']}, reason={result['reason']}")

# Reverse the invoice
reversal = env['account.move.reversal'].with_context(active_ids=invoice.ids, active_model='account.move').create({
    'reason': 'Overdue audit cleanup',
    'journal_id': invoice.journal_id.id,
})
reversal.reverse_moves()
for move in reversal.new_move_ids:
    if move.state == 'draft':
        move.action_post()
print(f"Reversed {invoice.name}")

env.cr.commit()
print("Overdue test complete.")
