# Debug AR lines after reversal
partner = env['res.partner'].search([('name', 'ilike', 'Small Café')], limit=1)
company = env.company
aml_domain = [
    ('partner_id', '=', partner.id),
    ('account_id.account_type', '=', 'asset_receivable'),
    ('parent_state', '=', 'posted'),
    ('company_id', '=', company.id),
    ('reconciled', '=', False),
]
print("AR lines for", partner.name)
for aml in env['account.move.line'].sudo().search(aml_domain):
    print(f"  {aml.move_id.name} {aml.move_id.move_type} balance={aml.balance} residual={aml.amount_residual} reconciled={aml.reconciled}")
print("Exposure:", partner._mna_compute_credit_exposure(company))
