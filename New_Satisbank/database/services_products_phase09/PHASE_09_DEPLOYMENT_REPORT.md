# Phase 09 deployment report
**Status: DEPLOYED AND VALIDATED**  
Database: satisbank_new (MariaDB 10.4.32)  
Import run: 1  
Deployment started: 2026-11-29 17:56:29 Asia/Taipei  
Validated: 2026-11-29 17:58:03 Asia/Taipei

## Authorization and scope
Deployment followed the user's conditional approval of sb_sp_import_runs, sb_sp_import_objects and sb_sp_product_versions and the 1,943-record staging package. All conditions passed before live DDL. The recorded conditional decision, executable approval and exact checksum pins are in deployment/USER_CONDITIONAL_AUTHORIZATION.json and deployment/USER_APPROVAL.json. No Phase 10 work was started.

Only those three tables were added. Existing schema definitions, operational tables, public release views, service taxonomy, recommendation thresholds and Flask/HTML/CSS/JavaScript files were preserved.

## Pre-deployment validation
- All 57 Phase 8 deliverables, every staged CSV/source archive and reviewed migration/importer/helper/package checksum passed.
- The live database exactly matched the reviewed baseline before creating a fresh protected checkpoint.
- The selected checkpoint was checksum/decryption verified and restored with exact schema/data fingerprints in a unique isolated database.
- All 72 existing integration tests passed after the Phase 9 test harness gained output-directory and expected-checkpoint parameters. The original test source is archived; the migration, importer and helper remained byte-identical to the reviewed versions.
- 26 deployment checks passed, including native rejection of an extra index, missing foreign key and changed column definition.
- Complete native definitions (types/defaults/nullability), constraints, check clauses, indexes, FK columns/actions, engine and collation of all three tables matched the isolated rehearsal.

## Controlled maintenance window
The deployment session acquired the named import lock **before the final live baseline verification** and retained it across migration/import/repeat validation. A separate session held READ locks on 27 existing non-import/application-owned tables. This prevented writes to users, preferences, saved banks and saved comparisons, including privileged connections; isolated SQL timeout probes demonstrated that protection. Existing operational/identity/taxonomy tables were also protected. No active transaction was killed.

No application server process was running, so no process needed suspension or restart. The controller includes pause/resume protection for detected application processes. The table write barrier remained active throughout post-deployment testing and was released afterward; no application files or database credentials/privileges were changed.

MariaDB DDL was applied separately because it implicitly commits. The data import used one InnoDB transaction and remapped package-local IDs. The outer import lock survived the importer's nested lock. The final live baseline under both protections exactly matched the selected checkpoint.

## Deployed records
| Table | Before | After | Added |
| --- | --- | --- | --- |
| sb_dataset_registry | 57 | 58 | 1 |
| sb_import_batches | 22 | 23 | 1 |
| sb_source_evidence | 13 | 1956 | 1943 |
| sb_source_files | 58 | 280 | 222 |
| sb_sp_import_objects | 0 | 5914 | 5914 |
| sb_sp_import_runs | 0 | 1 | 1 |
| sb_sp_product_versions | 0 | 517 | 517 |
| sb_stage_bank_evidence | 202 | 251 | 49 |
| sb_stage_fees | 96 | 558 | 462 |
| sb_stage_products | 116 | 605 | 489 |
| sb_stage_rates | 362 | 455 | 93 |
| sb_stage_records | 3322 | 5265 | 1943 |
| sb_stage_service_evidence | 1421 | 1615 | 194 |

The 1,943 generic staging records comprise 49 bank references, 517 product identities, 1,183 accepted published claims and 194 bank/category service references. The 93 rates and 462 fee/balance records are subsets of the claims. Other counts include typed projections, source evidence and audit ownership; they must not be summed as distinct financial claims.

Twenty-eight existing product identities were reused without overwriting their names, bank ownership or records; 489 product rows were new. All 517 source-supported publication versions were stored. Each of the 5,914 owned inserted rows has a rollback hash in the 5,914-row ownership ledger. The run audit contains one IMPORTED run.

## Preservation
| Protected table | Before | After | Data/schema preservation |
| --- | --- | --- | --- |
| users | 8 | 8 | Exact match |
| user_preferences | 2 | 2 | Exact match |
| sb_saved_banks | 2 | 2 | Exact match |
| sb_saved_comparisons | 1 | 1 | Exact match |
| sb_bank_identities | 49 | 49 | Exact match |
| sb_service_categories | 17 | 17 | Exact match |

Every pre-existing row in all 43 original objects remains identical after excluding the authorized inserted rows. The original schema definitions are unchanged. There are now 40 tables and 6 views, compared with 37 tables and 6 views beforehand. All 4,889 pre-existing input-file checksums covered by the integrity baseline remain unchanged. Phase 8 workbooks/CSVs, datasets, bank logos, account data and previous protected backups are preserved.

## Verification after deployment
- Existing integration suite: **72 passed, 0 failed**, rerun after deployment.
- Additional deployment checks: **24 passed, 0 failed**.
- All **97 foreign-key relationships** have zero orphan rows.
- Repeat import returned ALREADY_IMPORTED; all record/schema/audit fingerprints remained unchanged.
- A protected post-deployment checkpoint restored exactly, then the actual deployed run was rolled back only in that isolated copy. Every original record/schema was recovered and rollback audit history was retained.
- No test database, import lock or application write barrier remains.

The post-deployment suite compares live state with the separately verified protected post-deployment checkpoint; it does not overwrite or reinterpret the original pre-deployment baseline. Its isolated import/failure/rollback tests still restore the original pre-integration snapshot.

## Data-release restrictions and remaining issues
All imported publication proofs remain CORROBORATED. No operational VERIFIED rows, reviewer identities or validity dates were invented. Operational/public financial result sets remain unchanged; new staged financial terms will not appear as current offers or affect personalized recommendations until operational verification and release occur.

The seven rejected fee claims and duplicate claim occurrences are excluded from approved financial staging. Sixty-one category mappings remain NULL/unresolved. Four canonical/BSP bank-classification conflicts remain pending: SB-002, SB-004, SB-016 and SB-027. The 12 supported historical claims remain separately archived in Phase 8; existing historical records were preserved. Missing current terms, dates, loan details and local applicability remain data-curation limitations.

There are no unresolved deployment-validation failures. No frontend/backend module redesign or Phase 10 work was performed.

## Checkpoints and audit evidence
Pre-deployment protected checkpoint: .local-backups/services_products_phase09/pre_deployment_20261129T095523Z_f198177a.dpapi  
SHA-256: 9894b4eb754528e9cfd2bcef1f1b41e6ebb50343cf63ad246aa8c3afa71d4f44

Post-deployment protected checkpoint: .local-backups/services_products_phase09/pre_deployment_20261129T095650Z_16e01f87.dpapi  
SHA-256: df4a34be58f9a838ba2f19309f681ec88049f29daeb1189249169df8f2590f24

Both use Windows DPAPI CurrentUser and are excluded from review files. Complete before/after counts are in DATABASE_RECORD_COUNTS_BEFORE_AFTER.csv and DATABASE_IMPORT_SUMMARY.md. Full native proof, test results, lock state and rollback evidence are under deployment/.
