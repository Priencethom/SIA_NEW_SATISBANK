# Address migration proposal ? approval required

The inspected users table has no address column. The enhancement baseline contains seven users, two preferences and one saved-bank record.

Proposed change:

    ALTER TABLE users ADD COLUMN address VARCHAR(255) NULL AFTER full_name;

One nullable column only. Existing addresses remain NULL; no address is invented, no account/password/preference record is updated, and no index, table, release view or recommendation schema changes. The users table character set is inherited.

The protected pre-enhancement snapshot is .local-backups/registration_profile/pre_enhancement.dpapi. Its reference/hash is in integrity_baseline.json. Prior backups and baselines are unchanged.

This SQL is exercised only on a unique disposable satisbank_rp_test_* database during validation. It has not been applied to satisbank_new.

All eleven application changes are staged in proposed_files/ with original relative paths and tested in test_app/. The live application is unchanged until the user approves the schema change. Review REGISTRATION_PROFILE_ENHANCEMENT_REPORT.md, validation results, code_changes.patch and before/after screenshots before approval.

After approval: recheck current live counts/fingerprints and proposed target-file hashes; apply the single nullable column; deploy only the inventoried candidate files; run read-only integrity and smoke checks. Restart the local server to load the code. Do not run migrate_auth.py; that older migration has unrelated behavior.

DDL may briefly lock users and commits independently in MariaDB. A later rollback should restore the pre-enhancement application code and normally retain the harmless nullable column. Dropping the column requires separate approval once it could contain new addresses.

## Deployment outcome

The user approved and the migration was applied. The exact executed SQL appended address without AFTER full_name. See AUTHORIZED_SCHEMA_CHANGE.md for the separately recorded actual change; the original draft above is retained as proposal history. Do not rerun the applied migration.
