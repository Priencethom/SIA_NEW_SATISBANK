# Dashboard-only rollback

The enhancement makes no database schema/data changes. Do not restore an old database backup over live data: that could remove legitimate later activity.

1. Stop only the local Dashboard process identified by its exact dashboard_redesign/scripts/serve_dashboard.py command line.
2. Verify the protected .local-backups/dashboard_redesign/pre_redesign.dpapi checksum against integrity_baseline.json.
3. Use snapshot_dashboard.snapshot.unpack() under the same Windows account to decrypt the backup in memory. Never print, export or share its private SQL payload.
4. Restore only these three application's original file bytes from the backup's base64 application entries:
   - modules.py
   - templates/1-dashboard/dashboard.html
   - static/css/1-dashboard/dashboard.css
5. Remove only the two newly added Dashboard application files if no subsequent work depends on them: dashboard_data.py and static/js/dashboard.js.
6. Compare restored files to their baseline SHA-256 values and rerun read-only database integrity checks.
7. Restart the intended application checkout and verify the original Dashboard. Retain this enhancement's reports/screenshots as audit evidence.

If later application changes have occurred, merge the Dashboard-specific reversal after reviewing the current files instead of overwriting later work.

Do not restore/change the header, sidebar, authentication, onboarding, profile enhancement, recommendation algorithm, datasets, bank logos or Phase 9 evidence. These were not modified by the Dashboard implementation. No database rollback is required.

The previous local server's append-only runtime log is preserved; it should not be truncated to force an obsolete hash match.
