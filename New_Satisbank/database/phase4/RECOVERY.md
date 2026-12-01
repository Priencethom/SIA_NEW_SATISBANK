# Running and recovering Phase 4

Run these commands from New_Satisbank under the Windows account that created the backup. They reuse the existing MariaDB configuration and Python dependencies. The database server must be running locally.

```powershell
python -B database/phase4/scripts/phase4.py dry-run
python -B database/phase4/scripts/phase4.py isolated
python -B database/phase4/scripts/phase4.py live
```

Dry run checks the manifest, source hashes, source counts, geographic and service overlap, and row transformations. Its first run captures the protected pre-import backup and integrity baseline. Isolated mode decrypts and restores the backup to a uniquely named temporary database, checks the restore, imports every batch, exercises failure recovery, checks a repeat run and runs the existing authentication integration test against that database. The runner removes its temporary database on exit. Live mode repeats these gates before writing to satisbank_new. It then validates the application database and generates the final reports.

For a selected dataset, use an exact approved source stem. The importer also loads its dependencies and registers the manifest. A partial live run writes partial_import.json. The complete live command resumes the remaining batches and generates the full reconciliation.

```powershell
python -B database/phase4/scripts/phase4.py live --dataset interest_rates
```

## Recovering an interrupted import

1. Inspect sb_import_batches and sb_import_errors by batch ID. Errors record the source row and exception type or database error number. Inspect the corresponding CSV locally using its registered checksum. A successful batch commits its records and completion marker together.
2. A failed transaction rolls back all records for that dataset. A process interruption can leave a RUNNING batch with no committed payload. The MariaDB advisory lock is released when its connection closes. Investigate a still-active session before retrying.
3. Correct a reproducible loader fault in isolation. Source changes require a newly reviewed manifest and baseline. Keep prior backups and error records. Rerun the live command to recover the same batch ID. Each successful batch is skipped using its path and content hash. A second live pass checks idempotence.
4. If post-import validation fails, hold release and preserve the current database. Compare validation/live_import.json, validation/phase4_integrity_baseline.json and the restored baseline. Review affected batch IDs, child rows and source lineage before authorizing any compensating changes. Never apply the Phase 3 schema rollback to remove data.
5. For independent backup verification, run isolated mode. The restore reads the encrypted statement list only into memory, rebuilds base tables in parent order and views in dependency order, and checks data and structure. A signed-off production recovery must first preserve all post-backup account and preference changes. Review differences in a separate database before any live repair. This pipeline performs no live restore or record removal.

## Backup custody

.local-backups/phase4/pre_import.dpapi contains the database backup. Windows DPAPI CurrentUser encrypts it for the creating Windows profile. Keep the profile recovery material under separate authorized custody. The application .gitignore excludes .local-backups/. The baseline includes its SHA-256 and protected row digests. No account values are written to the reports. The Phase 3 backup and earlier integrity baselines retain their original checksums.

The configured account is reused locally. Isolated restore requires temporary database creation and deletion. Normal dataset writes are limited in code to registry, evidence, staging, compatibility, controlled vocabulary, demo and batch monitoring tables. Existing database accounts and grants are preserved.

