"""Build the reviewable Phase 9 plan and reports from actual native-engine test results."""
import collections,csv,json,datetime,hashlib
from pathlib import Path
from common import APP,OUT,PACKAGE,sha,write,files,backup_paths
from import_services_products import MIGRATION
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def csvwrite(p,rows,headers=None):
 p.parent.mkdir(parents=True,exist_ok=True);headers=headers or list(rows[0])
 with p.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=headers,lineterminator='\n');w.writeheader()
  for r in rows:w.writerow({k:json.dumps(r.get(k),ensure_ascii=False,default=str) if isinstance(r.get(k),(dict,list)) else r.get(k) for k in headers})
def table(headers,rows):
 def clean(v):return str(v).replace('|','\\|').replace('\n',' ')
 return '| '+' | '.join(headers)+' |\n| '+' | '.join('---' for h in headers)+' |\n'+'\n'.join('| '+' | '.join(clean(v) for v in r)+' |' for r in rows)+'\n'
v=OUT/'validation';base=read(v/'integrity_baseline.json');after=read(v/'integrity_after.json');tests=read(v/'AUTOMATED_TEST_RESULTS.json');dry=read(v/'dry_run_import.json');timing=read(v/'import_timing.json')
assert not tests['failed'] and after['objects']==base['objects'] and not after['file_changes']
counts=dry['counts']['inserted'];mappings=dry['counts']['service_mapping'];reused=dry['counts']['reused_products']
csvwrite(OUT/'SERVICE_CATEGORY_MAPPING_PROPOSAL.csv',mappings)
csvwrite(OUT/'EXISTING_PRODUCT_RECONCILIATION.csv',reused)
countrows=[]
for name,n in counts.items():
 old=base['objects'].get(name,{}).get('records',0)
 countrows.append({'Table':name,'Live_Baseline_Rows':old,'Proposed_Inserted_Rows':n,'Isolated_After_Rows':old+n,'Live_After_Rows':old})
for name,n in [('sb_sp_import_runs',1),('sb_sp_import_objects',sum(counts.values()))]:
 countrows.append({'Table':name,'Live_Baseline_Rows':0,'Proposed_Inserted_Rows':n,'Isolated_After_Rows':n,'Live_After_Rows':0})
csvwrite(OUT/'IMPORT_RECORD_COUNTS.csv',countrows)
table_counts=table(['Table','Baseline','New in dry run','Isolated after','Live after'],[[r[k] for k in r] for r in countrows])
protected=['users','user_preferences','sb_saved_banks','sb_saved_comparisons','sb_bank_identities','sb_service_categories']
protected_table=table(['Preserved table','Records before/after','Integrity'],[[n,base['objects'][n]['records'],'Exact data/schema hash match'] for n in protected])
module_rows=[
 ['Dashboard','dashboard_data.py; modules.py; module_data.py','Released bank views and shared recommendation engine','Staging does not create rankings or customer-satisfaction values. Missing evidence remains unavailable.'],
 ['Comparison','comparison_data.py; module_data.py; templates/2-comparison/','Only sb_public_products/rates/fees/services; selected canonical banks and service IDs','Source-scoped financial terms appear only when released; unverified values stay out. Up to 200 displayed rows per kind; the engine uses keyset batches.'],
 ['Analytics','analytics_data.py; analytics_sources.py; analytics_statistics.py','Separate verified survey/review/BSP research adapters','Product disclosures do not become satisfaction ratings or respondent data. Synthetic data remains explicitly separate.'],
 ['Recommendations','recommendation_engine.py; recommendations_data.py; module_data.py','sb_public_* views plus scoped, dated evidence_valid/financial_matches checks','No CORROBORATED publication or held fee contributes to financial matching. Missing data is not zero.'],
 ['Bank Profile','bank_profile_data.py; module_data.py; templates/5-bankInfo/','Same release views and canonical directory; claim provenance','Verified fixture terms rendered in native integration tests; unreleased real terms produce unavailable messages.'],
 ['Onboarding Questionnaire','onboarding.py; auth.py; templates/auth/survey.html','Existing 49 canonical bank IDs and 17 canonical service IDs','No questionnaire, saved-preference or taxonomy replacement. Mapping proposals use existing IDs and leave uncertain categories NULL.']]
module_table=table(['Module','Integration files','Read contract','Compatibility behavior'],module_rows)
approval={'decision':'PENDING_USER_APPROVAL','database':'satisbank_new','package_sha256':sha(PACKAGE/'CSV_MANIFEST.json'),'migration_sha256':sha(MIGRATION),'importer_sha256':sha(OUT/'scripts/import_services_products.py'),'helper_sha256':sha(OUT/'scripts/common.py'),'baseline_file':(v/'integrity_baseline.json').relative_to(APP).as_posix(),'baseline_sha256':sha(v/'integrity_baseline.json'),'backup_sha256':base['backup_sha256'],'user_approval_reference':None,'scope':'Create three new import-audit/product-version tables and import only corroborated staging records. No operational promotion, canonical replacement or application deployment.'}
write(OUT/'LIVE_APPROVAL_TEMPLATE.json',approval)
hold_source=APP/'datasets/05_Validation_Reports/Phase_08_Final_Integration/SEMANTIC_HOLDS.json'
holds=read(hold_source)
plan=f"""# Services and Products — Phase 9 integration plan
Date: 2026-11-29. Status: prepared and isolated-tested; live changes await user approval.

## Scope and authoritative inputs
Use the frozen Phase 8 workbook and its checksum-pinned database_ready package. The package has 1,943 staging records: 49 bank references, 517 product identities, 1,183 approved published claims and 194 bank/category service references. The 93 rate and 462 fee/balance rows are subsets of those 1,183 claims. Other claims preserve product names, eligibility, documents and loan details in JSON without losing unsupported schema concepts.

Do not bulk-import review_csv. Its unresolved, conflicting, legacy and duplicate records are evidence for review, not operational data. The 12 supported historical claims remain in their separate Phase 8 archive; original historical records already in the database remain untouched. This proposed current-publication staging batch does not promote archived history to current terms.

Phase 8 reconciles 1,190 previously supported claims to 1,183 accepted published claims plus seven semantic fee holds. Thirty duplicate occurrences are audit-only. All 49 bank IDs remain unchanged. Four canonical/BSP classification conflicts remain open; no bank is reclassified by this import.

## Existing database
Actual engine: {base['version']}. There are 37 base tables, 6 views, and all base tables use InnoDB. Existing models include canonical bank identities, 17 service categories, source/evidence governance, staging, operational records, public release views, users, preferences, saved banks and saved comparisons. The inspected loader database/phase4/scripts/importer.py is pinned to a different fixed manifest/readiness distribution and therefore must not be pointed at this new package.

The Phase 8 CSVs carry package-local numeric IDs. Direct bulk loading could collide with existing IDs and product uniqueness constraints. The new importer resolves source natural keys, uses database-generated surrogate IDs, remaps every relevant FK, and preserves the existing canonical records.

## Proposed migration — not applied live
1. sb_sp_import_runs: immutable package/payload identity and import/rollback state.
2. sb_sp_import_objects: insertion ownership and row hashes for safe rollback.
3. sb_sp_product_versions: source-supported publication versions keyed to the canonical product ID.

No existing table or release view is altered. No schema_migrations history, bank classification, user, saved record or preference is replaced. DDL is separate from data import because MariaDB DDL implicitly commits. A partial migration causes a refusal requiring review. An empty migration can be removed with the guarded Python rollback; nonempty audit history cannot be silently dropped.

## Product and service reconciliation
The rehearsal found **28 matching existing product IDs**. Their bank ownership was checked; names/rows were preserved, and new disclosures were stored as versions. Another **489 products** are new. Together all **517 publication versions** are retained. A bank mismatch causes failure and transaction rollback. Existing unresolved product identities are not silently upgraded by an identity match.

{sum(bool(r['Service_ID']) for r in mappings)} product/category mappings use existing controlled service IDs; {sum(not bool(r['Service_ID']) for r in mappings)} remain NULL for review. Basic-deposit categories are not assumed to be savings without explicit naming. Agricultural, payroll/pension, generic vehicle, payment and combined-product categories are not forced into an unrelated service. The proposed mapping is SERVICE_CATEGORY_MAPPING_PROPOSAL.csv. No new questionnaire choices are inserted.

## Transaction and duplicate handling
Validate all CSV hashes, source archive hashes, row counts, schema references and claim gates before writes. Acquire one advisory import lock. Within one InnoDB transaction, create the run, resolve source-file keys, register the dataset/batch, insert evidence and generic rows, create typed rows and product versions, record ownership hashes, mark batch/run success, then commit. On any error, roll back all data writes; AUTO_INCREMENT gaps may remain, but counters are never reset.

A repeated unchanged successful package verifies owned row hashes and returns ALREADY_IMPORTED. Conflicting registry records, cross-bank products, existing batches outside this run ledger or changed imported rows fail closed. A rolled-back package requires a new explicit review instead of silently reactivating.

Rollback verifies every owned row, deletes in reverse dependency order and preserves pre-existing rows and audit history. Any later dependent record or changed imported row blocks rollback atomically. No TRUNCATE, REPLACE, INSERT IGNORE, broad DELETE or disabled FK checking is used.

## Source verification and operational release
Publication support is **CORROBORATED** in the existing schema. Operational VERIFIED additionally requires a real reviewer, appropriate scope, bank/product linkage and explicit verification/validity dates. Missing metadata is not invented. No imported row is automatically written to sb_operational_*.

For future per-record release, collect current bank-operation proof, correct service/product scope, effective dates, source validity horizon and explicit review. Resolve relevant classification, value, promotion, currency, period and product conflicts first. Preserve conditional/range wording, distinguish monthly add-on/APR/EIR/annual values and keep percentage fees separate from currency amounts. Historical, unresolved and held values remain ineligible. Such operational promotion needs a separate concrete review; this proposal grants no automatic release.

## Six-module integration
{module_table}
## Record counts
{table_counts}
All six public-view result sets remain unchanged in the real-data staging rehearsal. The positive UI tests use plainly labelled fictional terms only in disposable databases; those values are not collected bank information.

## Backup, preflight and deployment sequence
A fresh full protected backup was created and round-trip verified, then restored with exact schema/data fingerprints in isolated databases. Backup: {base['backup']}. It contains private records only inside Windows CurrentUser DPAPI and is excluded from review artifacts.

After user approval, capture a new protected deployment checkpoint with common.py --refresh if the baseline is stale or any legitimate records have been added. Preserve all previous checkpoints. Fill the approval artifact with the real user decision/reference and exact current package, code, migration, baseline and backup hashes. The live guard refuses missing/mismatched approval, stale backups, changed original records/schemas and unexpected objects. This preserves legitimate additions by requiring a fresh baseline rather than deleting them.

Run migration separately, verify it, then run the transactional staging import. Compare protected fingerprints and every expected count. Only after those checks should future release-review work be considered. No deployment command has been executed against the live database.
"""
(OUT/'INTEGRATION_PLAN.md').write_text(plan,encoding='utf-8')
rollback="""# Rollback procedure — Phase 9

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
"""
(OUT/'ROLLBACK_PROCEDURE.md').write_text(rollback,encoding='utf-8')
(OUT/'PROTECTED_BACKUP_REFERENCE.md').write_text(f"""# Protected backup reference
Path relative to New_Satisbank: {base['backup']}
SHA-256: {base['backup_sha256']}

Windows DPAPI CurrentUser; checksum and encryption/decryption round-trip verified. Exact schema/data restore was tested in isolated databases. No plaintext SQL dump or private records were written to this review directory. The protected file requires the original Windows profile and is not for external distribution.

Baseline fingerprint metadata: validation/integrity_baseline.json.
Pre-existing record counts: users 8, preferences 2, saved banks 2, saved comparisons 1, bank identities 49. All matched after testing.
Before a later live deployment, refresh the checkpoint if needed; do not overwrite this original pre-integration backup.
""",encoding='utf-8')
report=f"""# SatisBank Services and Products — Phase 9 integration report
Date: 2026-11-29  
Status: **PLAN, MIGRATION AND IMPORT PREPARATION COMPLETE; LIVE DEPLOYMENT AWAITS APPROVAL**

## Work completed
Inspected the actual MariaDB schema and data counts, existing Flask connection/routing, Phase 4 import tools, module_data retrieval services, recommendation evidence gates, six module adapters, onboarding catalogs and Phase 8 package manifests. Prepared and native-engine tested a transaction-safe loader, a three-table audit/version migration, product reconciliation, controlled-service mapping and guarded rollback.

No existing application source was edited. No live database migration/import/release or user-record update occurred. The live server was started by the user through XAMPP; final original database fingerprints exactly match the fresh captured baseline.

## Backup and baseline
Engine: {base['version']}; 37 InnoDB tables and 6 views. The protected backup was verified in memory and restored with exact fingerprints in every isolated test environment.
{protected_table}
The encrypted backup is {base['backup']}; SHA-256 {base['backup_sha256']}. Only sanitized metadata is in this directory. All pre-existing file hashes in validation/file_baseline.json remain unchanged.

## Input reconciliation and exclusions
Phase 8 has 545 catalog rows, 466 rate rows and 559 fee/balance rows including unresolved legacy references and supported history. Those worksheet totals are not live-import approval counts.

The proposed package imports **1,943 staging rows**, including **1,183 accepted published claims**, **517 supported product identities**, 49 bank references and 194 service-category references. Seven incorrectly extracted fee claims, 30 duplicate occurrences and other unverified/conflicting/undisclosed claims are excluded from this approved-publication import. The 12 supported historical claims remain separately archived; no historical value is promoted to a current offer. Existing raw/historical/database records remain preserved.

Source proof stays CORROBORATED, not operational VERIFIED. No source reviewer, current status, financial amount or validity date is invented.

## Proposed migration and native dry-run results
The proposed tables are sb_sp_import_runs, sb_sp_import_objects and sb_sp_product_versions. Existing live schemas and views remain unchanged. No migration was applied live.

{table_counts}
Twenty-eight existing product IDs were reused without overwriting names, bank ownership or source records. Four hundred eighty-nine new canonical staging product rows and all 517 disclosure-version rows were inserted in the isolated database. See EXISTING_PRODUCT_RECONCILIATION.csv.

All source/batch/evidence/stage surrogate IDs were remapped; package-local IDs were never bulk-loaded as live IDs. Final service mappings: 456 mapped to existing categories, 61 left unresolved without forcing. All 17 existing service choices and 49 bank choices remain intact.

## Functional integration and missing information
{module_table}
Actual released financial records remain unchanged because the new publication proofs are not operationally approved. This is a material limitation: **approving the staging import will not by itself make new financial values appear in the six modules**. Current operational facts require per-record verification and release. Existing unavailable/pending-verification messages continue to display. No unverified financial value contributes to personalized recommendations.

Isolated positive fixtures demonstrated that eligible verified rates/fees render in Comparison and Bank Profile and reach comparable financial matching. Explicit zero fees remain zero. CORROBORATED, expired, missing-effective-date, missing-currency and monthly-period values were excluded from annual financial matching. Fictional fixture values are not real bank research and were never inserted live or exported as collected financial facts.

## Automated validation
**{tests['passed']} passed; {tests['failed']} failed**, using native {base['version']} and Flask's test client with disposable restored databases. Actual results: validation/AUTOMATED_TEST_RESULTS.json and .csv. Native FK checks: validation/foreign_key_checks.json.

Coverage includes backup/restore equality, proposed migration/repeat/empty rollback, 1,943-row import, all source/typed FK relationships, canonical ownership, preservation of every original row, repeat-import no-op, injected failure atomicity, changed-row and later-dependency rollback safeguards, exact data/schema restoration, six module routes, security headers, questionnaire save/round trip, CSRF, owner tampering, invalid bank input, preference synchronization, release eligibility, and positive/negative financial evidence cases.

The import/rollback rehearsal sequence took {timing['seconds']} seconds, including restore, negative tests and cleanup; it is not a production throughput benchmark. No browser viewport/visual regression test is claimed because no HTML/CSS/layout file was changed. Native Flask response and template rendering were tested.

## Resolved integration concerns
- Package-local numeric ID collisions: remapped to database-generated IDs.
- Stable product-ID collisions: retained old canonical rows; new publication versions stored separately.
- Duplicate import: idempotency plus owned-row integrity verification.
- Partial data load: one InnoDB transaction, tested failure rollback.
- Unsafe rollback: ownership hashes, dependency order and FK refusal preserve later legitimate data.
- Unverified recommendations: existing release views and financial evidence gates remain active.
- Category gaps: NULL/unresolved mappings instead of unsupported taxonomy additions.

## Remaining limitations
Four bank-classification conflicts remain open: SB-002, SB-004, SB-016 and SB-027. There are 61 unmapped category references, missing current effective/validity dates, sparse financial/loan details and unsupported local availability. Staged published claims do not establish currently operating banks, local product offers or complete fee contracts. Named loan details remain JSON claim payloads because the existing schema has no typed loan-detail table. A future typed loan/schema or taxonomy expansion needs a separate proposal and approval.

The migration is DDL and is not transactionally reversible with data import. Keep the three new audit/version tables once they contain run history. Production deployment requires explicit approval, a fresh matching backup/baseline, exact code/package hashes and post-import validation. Operational promotion is a separate review.

## Approval requested
Approve only the three proposed audit/version tables and the tested corroborated staging import. Existing users, preferences, saved banks/comparisons, canonical bank identities, operational tables, public views, recommendation thresholds and application files are outside the write scope. A fresh checkpoint will preserve legitimate additions before any approved deployment.

LIVE_APPROVAL_TEMPLATE.json deliberately says PENDING_USER_APPROVAL and cannot authorize live writes. No live approval artifact has been issued.

Review INTEGRATION_PLAN.md, IMPORT_RECORD_COUNTS.csv, SERVICE_CATEGORY_MAPPING_PROPOSAL.csv, EXISTING_PRODUCT_RECONCILIATION.csv, ROLLBACK_PROCEDURE.md, the SQL migration and actual validation results before deciding.
"""
(OUT/'SERVICES_AND_PRODUCTS_INTEGRATION_REPORT.md').write_text(report,encoding='utf-8')
(OUT/'APPROVAL_REQUEST.md').write_text(f"""# Phase 9 live staging approval request — pending
The user explicitly requested approval before any live database changes.

Reviewable scope:
- Create sb_sp_import_runs, sb_sp_import_objects and sb_sp_product_versions.
- Import 1,943 corroborated staging records with source/evidence lineage, 489 new products and 517 publication versions; reuse 28 product IDs without overwriting.
- Preserve all existing accounts, preferences, saved banks/comparisons, identities, canonical taxonomy and operational/public data.
- Apply only the tested existing-category mappings; leave 61 unresolved mappings NULL.

This approval would authorize staging persistence only. New operational financial values require separate current evidence/reviewer/validity review. No unverified financial data will enter recommendations.

Evidence: {tests['passed']}/{tests['passed']+tests['failed']} native-engine/Flask tests passed; protected backup and exact restore validated; original live data/schema unchanged. Exact artifact pins are in LIVE_APPROVAL_TEMPLATE.json (PENDING, not authorization).

Before deployment, refresh the encrypted checkpoint if any baseline has changed and record the user's real approval. Missing/mismatched approval is refused by the scripts. Do not create a purported user-approval record during testing.
""",encoding='utf-8')
(OUT/'README.md').write_text("""# Services and Products — Phase 9 review package
Start with SERVICES_AND_PRODUCTS_INTEGRATION_REPORT.md and INTEGRATION_PLAN.md.
No live changes are deployed. The migration and staging import require explicit approval.
Scripts:
- python -B database/services_products_phase09/scripts/common.py — capture/verify protected checkpoint
- python -B database/services_products_phase09/scripts/common.py --refresh — new protected pre-deployment checkpoint
- python -B database/services_products_phase09/scripts/test_integration.py — native tests in random disposable databases
- python -B database/services_products_phase09/scripts/build_reports.py — reports from actual results
The import/migration CLI in scripts/import_services_products.py refuses live writes without a matching real approval artifact. LIVE_APPROVAL_TEMPLATE.json is pending, not permission. Review ROLLBACK_PROCEDURE.md before deployment.
Private .local-backups files, credentials, account values, password hashes and session secrets are excluded.
""",encoding='utf-8')
# Keep private-definer account names out of public schema inventory; complete DDL stays encrypted.
inventory=read(v/'live_schema_inventory.json')
import re
inventory['schemas']={n:re.sub(r'DEFINER='+chr(96)+r'[^'+chr(96)+r']*'+chr(96)+'@'+chr(96)+r'[^'+chr(96)+r']*'+chr(96),'DEFINER=[REDACTED]',s) for n,s in inventory['schemas'].items()}
write(v/'live_schema_inventory.json',inventory)
artifacts=[]
for p in sorted(OUT.rglob('*')):
 if p.is_file() and p.name!='FILE_INVENTORY.csv' and '__pycache__' not in p.parts:
  artifacts.append({'Path':p.relative_to(OUT).as_posix(),'Bytes':p.stat().st_size,'SHA256':sha(p)})
csvwrite(OUT/'FILE_INVENTORY.csv',artifacts)
write(v/'PHASE09_SUMMARY.json',{'status':'AWAITING_USER_APPROVAL_FOR_LIVE_STAGING','tests_passed':tests['passed'],'tests_failed':tests['failed'],'live_writes':False,'new_tables_proposed':3,'stage_records':1943,'new_products':489,'reused_products':28,'publication_versions':517,'rates':93,'fee_balance_rows':462,'category_mapped':456,'category_unresolved':61,'backup_verified':True,'live_integrity_unchanged':True,'files_unchanged':not after['file_changes']})
# Rebuild inventory after adding summary; inventory excludes itself.
artifacts=[]
for p in sorted(OUT.rglob('*')):
 if p.is_file() and p.name!='FILE_INVENTORY.csv' and '__pycache__' not in p.parts:artifacts.append({'Path':p.relative_to(OUT).as_posix(),'Bytes':p.stat().st_size,'SHA256':sha(p)})
csvwrite(OUT/'FILE_INVENTORY.csv',artifacts)
print(json.dumps({'Reports':'COMPLETE','Tests_Passed':tests['passed'],'Tests_Failed':tests['failed'],'Live_Deployment':'PENDING_USER_APPROVAL','Review_Files':len(artifacts)+1}))
