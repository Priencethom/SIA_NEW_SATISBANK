# Phase 6 recovery

The encrypted archive is .local-backups/phase6/pre_integration.dpapi. It contains the full pre-Phase-6 database and the pre-edit Python, HTML, CSS and JavaScript application bytes. validation/integrity_baseline.json records file, object and record fingerprints. Previous archives and earlier baselines are preserved.

Windows DPAPI CurrentUser binds decryption to the creating Windows security context and its profile keys. The backup was restored and fingerprint-checked from that context during isolated validation. Retain that context for recovery.

From New_Satisbank, run python -B database/phase6/scripts/verify.py to restore into a uniquely named temporary database, run isolated module and authentication checks, remove the temporary database, and verify the live database read-only. Python, the application dependencies, websocket-client and the installed Edge browser are required for browser checks.

For application rollback, suspend application traffic, preserve the current application and database, then recover only the existing changed application files listed in validation/modified_files.csv from snapshot.unpack()["application"]. Each value is base64-encoded bytes. Write those exact bytes and compare them with the original checksums. Review removal of new modules.py, module_data.py, shared module templates and system_modules.css/js after restoring app.py and auth.py. Preserve all Phase 6 reports and backups.

The database schema has no Phase 6 migration to reverse. Saved-bank and preference changes made by real users after deployment must be retained. Avoid replacing the live database with the snapshot. Restore into a separate database and review a forward recovery if database repair is needed.

Application rollback restores the former static Bank Profile and recommendation matching paths. Keep access controlled while reviewing the risk of presenting those older outputs. Review backward compatibility of preference records and bookmarks saved after the archive before reopening traffic.

The automated tests use disposable accounts, preferences, bookmarks, scoped evidence and operational fixtures only inside the temporary database. The final live fingerprints confirm that these fixtures were excluded from the application database.

