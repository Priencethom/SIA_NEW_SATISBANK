# Phase 7 application recovery

The protected archive is .local-backups/phase7/pre_integration.dpapi. It contains the entire pre-Phase-7 database and exact application Python, HTML, CSS and JavaScript bytes. validation/integrity_baseline.json stores database definitions, counts, row fingerprints and file checksums. Earlier archives remain preserved.

Windows DPAPI CurrentUser binds decryption to the creating Windows security context and profile keys. Restore verification passed from the same local coding context. Preserve that context for recovery.

Run python -B database/phase7/scripts/verify.py from New_Satisbank to restore a unique disposable database, run algorithm and integration tests, remove that database, and compare the live database read-only. The installed app dependencies, Edge and websocket-client are needed for browser checks.

For a code rollback, suspend application traffic and preserve the current application and database. Use snapshot.unpack()["application"] from database/phase7/scripts to retrieve the original base64-encoded file bytes. Restore only the modified pre-existing application files listed in validation/modified_files.csv and compare the hashes with the baseline. Review removal of recommendation_engine.py, recommendation_config.py and templates/recommendation_parts.html after restoring their callers.

There is no Phase 7 schema migration or persistent recommendation store to reverse. Retain all accounts, bookmarks and preferences saved after the snapshot. Any database repair should first restore into an independent database and reconcile post-backup user activity.

Rollback restores the Phase 6 Recommendations readiness page and Dashboard placeholder section. Keep all Phase 7 reports, evidence and test artifacts for review. Fictional test evidence was confined to the disposable database. The final live fingerprint comparison verifies its exclusion from satisbank_new.

