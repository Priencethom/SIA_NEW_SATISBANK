# Application recovery

The protected Phase 5 archive is .local-backups/phase5/pre_integration.dpapi. It contains a full database snapshot and exact pre-edit bytes of auth.py, survey.html, survey.css, auth.js and test_auth.py. integrity_baseline.json records the original file and database fingerprints. Previous backups and baselines were retained.

Windows DPAPI CurrentUser binds decryption to the creating Windows security context. Restoration was verified in the same execution context used by the local coding environment. An elevated process under a different security context could not decrypt this archive. Preserve access to the creating profile and its DPAPI keys.

To examine the backup or test restoration, use snapshot.unpack() or snapshot.isolated() from database/phase5/scripts under that context. The isolated context restores all schema objects and records, checks hashes, yields the temporary database name and removes that database on exit. No credentials or personal rows are printed.

For an application rollback, stop new onboarding submissions, preserve the current application files and database, then recover only the five pre-edit application files from the archive's application dictionary. Each value is base64-encoded bytes. Check each restored file against integrity_baseline.json. Remove the newly introduced onboarding.py only after the old auth.py has been restored and reviewed.

The old survey implementation cannot interpret every canonical selection introduced by Phase 5. Preserve all version 2 records when rolling back code. Review a forward compatibility adapter or retain the Phase 5 preference reader for profile access before reopening onboarding. An application rollback requires a compatibility review for preferences saved after the backup.

The live database received no Phase 5 test accounts or preference changes during implementation. Restoring the pre-Phase-5 database over later user activity would discard that activity. Use a separate restore and a reviewed, data-preserving recovery plan if database repair is needed. Keep the existing schema and all earlier backups.

