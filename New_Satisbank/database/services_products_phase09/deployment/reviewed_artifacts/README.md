# Services and Products — Phase 9 review package
Start with SERVICES_AND_PRODUCTS_INTEGRATION_REPORT.md and INTEGRATION_PLAN.md.
No live changes are deployed. The migration and staging import require explicit approval.
Scripts:
- python -B database/services_products_phase09/scripts/common.py — capture/verify protected checkpoint
- python -B database/services_products_phase09/scripts/common.py --refresh — new protected pre-deployment checkpoint
- python -B database/services_products_phase09/scripts/test_integration.py — native tests in random disposable databases
- python -B database/services_products_phase09/scripts/build_reports.py — reports from actual results
The import/migration CLI in scripts/import_services_products.py refuses live writes without a matching real approval artifact. LIVE_APPROVAL_TEMPLATE.json is pending, not permission. Review ROLLBACK_PROCEDURE.md before deployment.
Private .local-backups files, credentials, account values, password hashes and session secrets are excluded.
