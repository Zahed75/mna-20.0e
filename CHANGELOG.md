# Changelog

## 2026-12-17 — B00/B01 infrastructure + B03/B04/B07/B08 core modules

### Added
- Project tracking: `MASTER_PLAN.md`, `PROGRESS.md`, `EXECUTION_STATE.json`, `CHANGELOG.md`, `AGENTS.md`.
- Documentation: `docs/REQUIREMENTS_MATRIX.md`, `docs/DESIGN_DECISIONS.md`, `docs/DEMO_GUIDE.md`, `docs/QA_REPORT.md`, `docs/SESSION_HANDOFF.md`.
- Infrastructure: `.env.example`, `docker-compose.production.yml`, `docker-compose.staging.yml`, `config/odoo.conf.template`, `config/nginx/mna.conf.template`.
- Deployment scripts: `scripts/preflight.sh`, `scripts/bootstrap.sh`, `scripts/deploy.sh`, `scripts/healthcheck.sh`, `scripts/backup.sh`, `scripts/restore.sh`, `scripts/rollback.sh`, `scripts/install_modules.sh`, `scripts/upgrade_modules.sh`, `scripts/docker-entrypoint.sh`, `scripts/seed_demo.py`.
- `custom_addons/mna_base/`: security groups, partner KYC workflow, cancellation/audit log models, duplicate check wizard.
- `custom_addons/mna_batch/`: `stock.lot` extension, PO-driven batch generation, transaction-safe batch sequence, GRN receipt update, Code128 batch label report.
- `custom_addons/mna_pos/`: POS config/order/line extensions, backend lot and credit validation, OWL extension stubs, receipt template.
- `custom_addons/mna_sales_sourcing/`: `mna.credit.override` model and sequence.
- `custom_addons/mna_costing/`, `mna_daybook/`, `mna_uae_docs/`: dependency-shell manifests.
- Unit tests for KYC, batch generation, and POS validation.

### Changed
- `Dockerfile`: removed baked secrets, added entrypoint config check, excluded `db_expiry_guard` from image.
- `.gitignore` and `.dockerignore`: added config secrets, backups, runtime files.
- `README.md`: rewritten for MNA project context.

### Blockers
- SSH access to VPS unavailable.
- Local Docker and compatible Python unavailable.
- Enterprise source in public repository flagged for action.
