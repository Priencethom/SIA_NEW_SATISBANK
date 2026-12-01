# Rollback instructions — deployed Phase 09 run 1
Prepared 2026-11-29 17:58:03 Asia/Taipei. Rollback is available and has been tested against an exact isolated restore of the actual deployed checkpoint. **No live rollback was performed.**

## Scope and authorization
A live rollback is a separate operational action: run it only when explicitly instructed. Do not restore an old database dump over live data or reset AUTO_INCREMENT counters. Preserve every later legitimate record.

## Available recovery points
- Verified pre-deployment checkpoint: .local-backups/services_products_phase09/pre_deployment_20261129T095523Z_f198177a.dpapi
- Verified post-deployment checkpoint: .local-backups/services_products_phase09/pre_deployment_20261129T095650Z_16e01f87.dpapi
- Approved baseline: database/services_products_phase09/validation/pre_deployment_20261129T095523Z_f198177a.json
- Deployment authorization/pins: database/services_products_phase09/deployment/USER_APPROVAL.json
- Import run: 1; rollback-owned rows: 5,914.
- Ownership ledger: sb_sp_import_objects; original row hashes and reverse dependency order are recorded.

## Procedure
1. Inspect the current run, data changes and dependencies. Take a new protected recovery checkpoint without overwriting either saved checkpoint.
2. Re-establish the tested maintenance barrier and acquire the import lock before the final live baseline/ownership verification. Do not run a bare rollback while application writes are active.
3. Verify code/package/approval/checkpoint hashes. The existing live guard refuses stale approvals/backups, changed original records, changed owned rows or unexpected schemas. A newer backup does not automatically replace the approved pre-deployment comparison baseline; any intervening legitimate changes require explicit review and renewed rollback authorization.
4. Invoke loader.rollback_import(c, 1, approval_path) on the **same connection c that holds the outer import lock**, inside paused_application_processes() and application_read_barrier(LIVE). These functions are in deployment_support.py and import_services_products.py and were tested together in the rehearsal. Release the outer lock in a finally block and always exit the barrier/process contexts. Do not launch the standalone rollback CLI on another connection while the outer lock is held; that second connection would wait on the existing lock. Do not bypass the guard if the checkpoint has aged beyond its allowed window or later records exist.
5. The transaction checks every owned row hash, deletes only owned inserted rows in reverse FK order, removes that run's ownership entries and retains a ROLLED_BACK audit run. Changed rows or later dependent records block the entire transaction.
6. Verify every original schema/data fingerprint, all 97 FK relationships, account/preferences/bookmark/identity counts, operational/public views and file hashes. Record actual recovery results before releasing maintenance.
7. Retain audit tables/history. Automatic migration rollback refuses nonempty run history. Removing audit tables after a deployed run needs a separate archival proposal, not DROP/TRUNCATE.

## Tested behavior
The 72-test suite proved injected import failure rollback, duplicate prevention, changed-row rollback refusal, dependent-record rollback refusal without partial deletion, exact restoration, and preservation of original rows. An exact restore of the actual deployed checkpoint then successfully rolled back run 1, recovered all 43 original object fingerprints and retained audit history. See deployment/DEPLOYED_CHECKPOINT_ROLLBACK_TEST.json.

The current deployment remains active. Phase 10 has not started.
