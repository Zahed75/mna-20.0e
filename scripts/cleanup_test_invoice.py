# Reverse the test invoice created during credit audit.
partner = env['res.partner'].search([('name', 'ilike', 'Small Café')], limit=1)
invoice = env['account.move'].search([
    ('partner_id', '=', partner.id),
    ('move_type', '=', 'out_invoice'),
    ('name', '=', 'INV/2026/00001'),
    ('state', '=', 'posted'),
], limit=1)
if invoice:
    reversal = env['account.move.reversal'].with_context(active_ids=invoice.ids, active_model='account.move').create({
        'reason': 'Audit cleanup',
        'journal_id': invoice.journal_id.id,
    })
    reversal.reverse_moves()
    # Post the reversal if it is in draft
    for move in reversal.new_move_ids:
        if move.state == 'draft':
            move.action_post()
    print(f"Reversed {invoice.name}; reversal moves: {reversal.new_move_ids.mapped('name')}")
else:
    print("Test invoice not found")

# Verify exposure
status = partner.mna_get_credit_status(company=env.company, additional_amount=0.0)
print(f"Exposure after cleanup: {status['exposure']}")
env.cr.commit()
