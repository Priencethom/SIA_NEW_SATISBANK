# Rollback instructions

Current state: the explicitly approved address column and eleven files are deployed and validated. No rollback was performed.

Immediate pre-deployment protected snapshot: .local-backups/registration_profile/pre_deployment.dpapi. The earlier pre_enhancement.dpapi is also preserved.
Immediate pre-deployment baseline: pre_deployment_integrity_baseline.json. The original integrity_baseline.json remains unchanged.
Candidate file paths and original/candidate checksums: modified_files.csv.

If a rollback is subsequently authorized:
1. Stop the local server and preserve a new protected snapshot of current accounts/preferences and any addresses added after deployment.
2. Compare target-file checksums to the applied inventory. Preserve intervening user edits rather than overwriting them.
3. Restore only the inventoried application files from the protected pre-enhancement application snapshot. Keep bank logos, datasets and Phase 9A research untouched.
4. Normally retain the backward-compatible nullable address column. Do not drop a column that could contain new private addresses; dropping it requires separate approval.
5. Do not restore the entire old database, reset satisbank_new, delete accounts, reimport Phase 4, run migrate_auth.py or overwrite passwords/preferences as a rollback shortcut.
6. Restart the server and compare user/preference/saved-bank counts, existing account fields and release/data fingerprints. Address data stays private even when the old UI is restored.

The isolated test runner restores/drops only its own unique satisbank_rp_test_* database. The approved address-column migration was executed; no rollback or live restore was performed.
