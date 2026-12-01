# Phase 8 recovery

The protected database and application archive is .local-backups/phase8/pre_integration.dpapi. validation/integrity_baseline.json records pre-change definitions, record fingerprints, application and dataset checksums. Previous archives, prior validation reports and the Phase 7 review ZIP are preserved.

The archive uses Windows DPAPI CurrentUser and requires the creating Windows security context and profile keys. Isolated restoration and fingerprint comparison passed before mutation tests.

To verify restoration and run the complete suite from New_Satisbank, use python -B database/phase8/scripts/verify.py. It restores a unique temporary database, checks the baseline, runs tests, removes that database and compares the live database read-only.

For code recovery, suspend traffic and preserve the current application and database. Use snapshot.unpack()["application"] from database/phase8/scripts to retrieve exact original application bytes. Restore the pre-existing changed files in validation/modified_files.csv and check each against the baseline. Keep the Phase 8 scripts, reports and defect evidence.

Original requirements.txt bytes are protected in .local-backups/phase8/pre_requirements.dpapi. They were recovered from the unchanged pre-Phase-8 review ZIP and matched the Phase 8 baseline fingerprint before encryption. Supplemental backup metadata is in validation/supplemental_backup.json. Decrypt this archive through the same DPAPI context and restore the base64-encoded dependency file when rolling back.

Phase 8 has no schema migration. A database restore over later user activity would lose that activity. Restore into a separate database and review a data-preserving forward recovery if database repair is needed.

The default threshold remains 70% and the weighted formulas remain unchanged. Reverting code restores the earlier invalid-weight/configuration behavior and financial-zero label defect. Review that risk before reopening traffic.

No isolated account, bookmark, preference or operational fixture is left in satisbank_new. Live integrity comparison covers all records and schema definitions.

