# Rollback procedure — Phase 9

No live change has occurred. These procedures are prepared and native-engine tested.

1. Identify the approved import run and take another protected checkpoint before a deployment rollback.
2. Stop concurrent import/release work; use the importer advisory lock.
3. Run import_services_products.py rollback --database <approved-target> --run-id <run> --live-approval <approved-file>.
4. The script checks the original protected baseline, validates every owned row hash and removes only that run's new rows in reverse FK order. It keeps a ROLLED_BACK audit run. Changed rows or later dependent records stop the entire rollback; do not delete those legitimate additions.
5. Recheck all original table/schema fingerprints, public views, protected account/saved data and expected counts. No original row should be missing or changed.
6. Do not restore a whole old dump over live data: that would lose legitimate later records. The DPAPI backup is a recovery checkpoint; restore it only into a unique isolated database to inspect or recover selectively.
7. For an unused migration, rollback-migration drops the three new tables only when all are empty. Once audit history exists it refuses; retain that history or design a separately approved archival migration.
8. Preserve original workbooks, CSVs, datasets, source evidence, reports, bank identities, photos and prior backups. AUTO_INCREMENT gaps are harmless and are not reset.

Native tests exercised injected mid-import failure, repeat-import no-op, changed-row rollback refusal, dependent-row rollback refusal with atomic recovery, exact successful rollback, and empty migration removal. All tests used random satisbank_sp9_test_<uuid> databases removed afterward.
