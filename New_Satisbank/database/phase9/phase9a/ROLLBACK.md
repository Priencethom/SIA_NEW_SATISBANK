# Phase 9A rollback instructions

Phase 9A scripts make no application, dataset, identity, preference, operational or schema changes. Concurrent additions are documented in evidence/baseline_differences.json and are not reverted. No database rollback is required or authorized.

Protected backup: New_Satisbank/.local-backups/phase9a/pre_verification.dpapi.
Baseline: database/phase9/phase9a/integrity_baseline.json.
Final comparison: evidence/integrity_after.json and evidence/integrity_before_after.json.

1. Preserve the Phase 9A directory and earlier phase outputs for review.
2. Compare all live table/view and schema fingerprints with integrity_baseline.json. Four exact-baseline checks fail because one user, one preference, one saved bank and three logo files appeared concurrently. The original five accounts/one preference remain byte-equivalent. Do not delete additions or reset the baseline to hide differences. Released operational records remain zero.
3. Compare original/cleaned and all preexisting file checksums. The Phase 9A authorized addition outside phase9 is the protected backup. Three separately created logo files are also present and must be preserved pending clarification.
4. To withdraw the research, archive or remove only database/phase9/phase9a/ after confirming its resolved absolute path. Do not remove other phases, datasets or any .local-backups content. No removal command is executed by this phase.
5. If an unrelated later action changes the live system, stop writes and investigate before restoring. Obtain explicit approval for the concrete restore plan. First preserve a new protected backup of the then-current system; a restore could otherwise erase later accounts or preferences.
6. The backup is Windows DPAPI protected and requires the original Windows user/profile protection context. Verify its SHA-256 against baseline.backup_sha256. snapshot.unpack() can check decryption/parsing in memory; it writes no plaintext dump and restores nothing.
7. Never reset/recreate satisbank_new, reimport Phase 4 data, copy hashes/passwords into review documents, or apply proposed CSVs as a rollback step.

All previous backups are preserved. No restore, schema change or rollback database write was performed.
