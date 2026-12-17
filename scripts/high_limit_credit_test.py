# Test high-limit customer scenarios with limit 10000
partner = env['res.partner'].search([('name', 'ilike', 'Green Mart Wholesale')], limit=1)
company = env.company
original_limit = partner.mna_credit_limit
partner.mna_credit_limit = 10000.0

print(f"Partner: {partner.name}, Temp limit: {partner.mna_credit_limit}")
status = partner.mna_get_credit_status(company=company, additional_amount=0.0)
print(f"Current exposure: {status['exposure']}")

# Create an invoice for 8000
product = env['product.product'].search([('name', 'ilike', 'Fresh Tomatoes')], limit=1)
invoice = env['account.move'].create({
    'move_type': 'out_invoice',
    'partner_id': partner.id,
    'invoice_line_ids': [(0, 0, {
        'product_id': product.id,
        'quantity': 1,
        'price_unit': 8000.0,
    })],
})
invoice.action_post()
print(f"Created invoice {invoice.name} for {invoice.amount_total}")

status = partner.mna_get_credit_status(company=company, additional_amount=0.0)
print(f"Exposure after invoice: {status['exposure']}")

s = partner.mna_get_credit_status(company=company, additional_amount=1000.0)
print(f"1. Additional 1000 with 8000 exposure (limit 10000): blocked={s['blocked']} (should be False)")

s = partner.mna_get_credit_status(company=company, additional_amount=3000.0)
print(f"2. Additional 3000 with 8000 exposure (limit 10000): blocked={s['blocked']} (should be True)")
print(f"   Reason: {s['reason']}")

# Exact limit: 10000 - 8000 = 2000
s = partner.mna_get_credit_status(company=company, additional_amount=2000.0)
print(f"3. Additional 2000 (exact limit): blocked={s['blocked']} (should be False)")

# Reverse the invoice
reversal = env['account.move.reversal'].with_context(active_ids=invoice.ids, active_model='account.move').create({
    'reason': 'Audit cleanup',
    'journal_id': invoice.journal_id.id,
})
reversal.reverse_moves()
for move in reversal.new_move_ids:
    if move.state == 'draft':
        move.action_post()
print(f"Reversed {invoice.name}")

# Restore limit
partner.mna_credit_limit = original_limit

status = partner.mna_get_credit_status(company=company, additional_amount=0.0)
print(f"Exposure after reversal: {status['exposure']}")

env.cr.commit()
print("High-limit credit test complete.")
