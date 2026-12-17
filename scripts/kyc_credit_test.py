# Test KYC suspended blocks credit sale attempt
partner = env['res.partner'].search([('name', 'ilike', 'Small Café')], limit=1)
config = env['pos.config'].search([('name', 'ilike', 'MNA Wholesale')], limit=1)

print("Before KYC change:", partner.name, "KYC:", partner.mna_kyc_status, "Eligible:", partner.mna_is_pos_eligible)

# Simulate KYC suspended
partner.mna_kyc_status = 'suspended'
env.cr.commit()
print("Set KYC to suspended")

# Re-read eligibility
partner.invalidate_recordset()
print("After suspension - Eligible:", partner.mna_is_pos_eligible)

# Test POS credit validation
result = env['pos.order']._mna_validate_customer_credit(partner.id, 10.0, config.id)
print("Credit validation result:", result)

# Restore approved
partner.mna_kyc_status = 'approved'
env.cr.commit()
print("Restored KYC to approved")
