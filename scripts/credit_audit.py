# Comprehensive credit control audit script for Odoo shell.
partner = env['res.partner'].search([('name', 'ilike', 'Small Café')], limit=1)
company = env.company
config = env['pos.config'].search([('name', 'ilike', 'MNA Wholesale')], limit=1)

print("=" * 60)
print("CREDIT CONTROL AUDIT")
print("=" * 60)
print(f"Partner: {partner.name}")
print(f"Credit limit: {partner.mna_credit_limit}")
print(f"KYC status: {partner.mna_kyc_status}")
print(f"POS eligible: {partner.mna_is_pos_eligible}")

# 1. Baseline exposure
status = partner.mna_get_credit_status(company=company, additional_amount=0.0)
print(f"\n1. Baseline exposure: {status['exposure']}, available: {status['available']}")

# 2. Test allowed additional amount
allowed_amount = status['available'] - 1
s = partner.mna_get_credit_status(company=company, additional_amount=allowed_amount)
print(f"2. Additional {allowed_amount}: blocked={s['blocked']} (should be False)")

# 3. Test blocked additional amount
blocked_amount = status['available'] + 1
s = partner.mna_get_credit_status(company=company, additional_amount=blocked_amount)
print(f"3. Additional {blocked_amount}: blocked={s['blocked']} (should be True)")
print(f"   Reason: {s['reason']}")

# 4. Test zero credit limit
original_limit = partner.mna_credit_limit
partner.mna_credit_limit = 0
s = partner.mna_get_credit_status(company=company, additional_amount=10.0)
print(f"4. Zero credit limit, additional 10: blocked={s['blocked']} (should be True)")
partner.mna_credit_limit = original_limit

# 5. Test exact credit limit (exposure already 5.18; adding 94.82 hits 100.00)
exact_amount = partner.mna_credit_limit - status['exposure']
s = partner.mna_get_credit_status(company=company, additional_amount=exact_amount)
print(f"5. Exact limit additional {exact_amount}: blocked={s['blocked']} (should be False)")

# 6. Test KYC suspended
original_kyc = partner.mna_kyc_status
partner.mna_kyc_status = 'suspended'
partner.invalidate_recordset()
result = env['pos.order']._mna_validate_customer_credit(partner.id, 10.0, config.id)
print(f"6. KYC suspended: blocked={result['blocked']} (should be True)")
print(f"   Reason: {result['reason']}")
partner.mna_kyc_status = original_kyc

# 7. Manager credit override
override = env['mna.credit.override'].create({
    'partner_id': partner.id,
    'requested_by': env.user.id,
    'reason': 'Audit test override',
    'amount': 200.0,
})
override.action_approve()
result = env['pos.order']._mna_validate_customer_credit(partner.id, 150.0, config.id, override_id=override.id)
print(f"7. Approved override for 150: blocked={result['blocked']} (should be False)")
override.state = 'rejected'
result = env['pos.order']._mna_validate_customer_credit(partner.id, 150.0, config.id, override_id=override.id)
print(f"8. Rejected override for 150: blocked={result['blocked']} (should be True)")

# Cleanup
override.unlink()

# 9. Verify display fields now compute exposure
partner.invalidate_recordset()
print(f"9. Display exposure: {partner.mna_credit_exposure}, available: {partner.mna_available_credit}")

env.cr.commit()
print("\nCredit audit complete.")
