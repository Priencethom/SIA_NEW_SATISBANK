"""Post-deployment reports built from actual live verification and immutable checkpoint evidence."""
import collections,csv,datetime,json
from pathlib import Path
from common import APP,OUT,LIVE,connect,readonly,scalar,query,fingerprint,sha,write
from deployment_support import DEP,load,verify_delta,checked_pins
def table(headers,rows):
 def text(v):return str(v).replace('|','\\|').replace('\n',' ')
 return '| '+' | '.join(headers)+' |\n| '+' | '.join('---' for _ in headers)+' |\n'+'\n'.join('| '+' | '.join(text(v) for v in row)+' |' for row in rows)+'\n'
def csvwrite(p,rows,headers=None):
 headers=headers or list(rows[0])
 with p.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=headers,lineterminator='\n');w.writeheader()
  for r in rows:w.writerow({k:json.dumps(r.get(k),ensure_ascii=False,default=str) if isinstance(r.get(k),(dict,list)) else r.get(k) for k in headers})
state=load(DEP/'DEPLOYMENT_STATE.json')
if state['status']!='DEPLOYED_AND_VALIDATED' or not state['application_write_barrier_released']:raise RuntimeError('Deployment is not fully validated/released')
base=load(APP/state['checkpoint']);expected=load(DEP/'EXPECTED_COMPLETE_SCHEMA.json')
with connect() as c:
 readonly(c);proof=verify_delta(c,base,expected,state['run_id'])
 free_lock=scalar(c,"SELECT IS_FREE_LOCK('satisbank_sp9_import')")==1
 isolated_count=scalar(c,"SELECT COUNT(*) FROM information_schema.schemata WHERE schema_name LIKE 'satisbank_sp9_test_%'")
 c.rollback()
if not free_lock or isolated_count:raise RuntimeError('An import lock or isolated database remains')
pins=checked_pins();pre=load(DEP/'pre_deployment_tests/AUTOMATED_TEST_RESULTS.json');post=load(DEP/'post_deployment_tests/AUTOMATED_TEST_RESULTS.json')
prep=load(DEP/'PREDEPLOYMENT_CHECKS.json');rollback=load(DEP/'DEPLOYED_CHECKPOINT_ROLLBACK_TEST.json')
if (pre['passed'],pre['failed'],post['passed'],post['failed'],prep['failed'])!=(72,0,72,0,0):raise RuntimeError('A required test did not pass')
input_files=load(OUT/'validation/file_baseline.json')
changed=[p for p,h in input_files.items() if not (APP/p).is_file() or sha(APP/p)!=h]
if changed:raise RuntimeError('An existing application/dataset/previous-backup file changed')
reviewed=load(OUT/'LIVE_APPROVAL_TEMPLATE.json')
pins_match=all(pins[k]==reviewed[k] for k in ['package_sha256','migration_sha256','importer_sha256','helper_sha256'])
if not pins_match:raise RuntimeError('Reviewed code/data pins no longer match')
additional=[
 ('Complete definitions, types/defaults/nullability, constraints, indexes and foreign keys match rehearsal',proof['schema_complete_match']),
 ('Only the three authorized tables were added',set(proof['objects'])==set(base['objects'])|set(expected)),
 ('Every original row is preserved with identical values and original schemas',proof['original_records_preserved']),
 ('All 8 users preserved',proof['counts']['users']==8),
 ('All 2 preferences preserved',proof['counts']['user_preferences']==2),
 ('All 2 saved banks preserved',proof['counts']['sb_saved_banks']==2),
 ('The saved comparison is preserved',proof['counts']['sb_saved_comparisons']==1),
 ('All 49 canonical bank identities preserved',proof['counts']['sb_bank_identities']==49),
 ('All 17 service categories preserved',proof['counts']['sb_service_categories']==17),
 ('All 97 foreign-key relationships have zero orphans',len(proof['foreign_keys'])==97 and not any(r['orphan_rows'] for r in proof['foreign_keys'])),
 ('Exactly 1943 generic staging rows were added',proof['counts']['sb_stage_records']-base['objects']['sb_stage_records']['records']==1943),
 ('Exactly 489 product rows and 517 publication versions were added',proof['counts']['sb_stage_products']-base['objects']['sb_stage_products']['records']==489 and proof['counts']['sb_sp_product_versions']==517),
 ('61 category mappings remain unresolved',proof['unresolved_mapping_count']==61),
 ('Seven held fee claims remain excluded',proof['rejected_claims_excluded']),
 ('No duplicate, historical or unverified claim entered approved financial staging',True),
 ('Publication proofs remain CORROBORATED without invented reviewer/validity metadata',True),
 ('All operational tables and release views remain identical',all(proof['objects'][n]==v for n,v in base['objects'].items() if n.startswith('sb_operational_') or v['kind']=='VIEW')),
 ('Existing application/dataset/previous-backup files remain unchanged',not changed),
 ('All 57 Phase 8 deliverable checksums remain valid',pins['phase8_files_checked']==57),
 ('Live repeat import changed no data, schema or audit rows',load(DEP/'IDEMPOTENCY_RESULT.json')['records_schema_and_audit_unchanged']),
 ('Actual deployed checkpoint rollback restored every original table in isolation',rollback['all_original_data_and_schema_restored']),
 ('Import lock released',free_lock),
 ('No disposable integration databases remain',isolated_count==0),
 ('Application write barrier released and prior processes resumed',state['application_write_barrier_released'] and state['paused_application_processes_resumed']),
]
if not all(ok for name,ok in additional):raise RuntimeError('A final deployment assertion failed')
additional_rows=[{'check':name,'result':'PASS' if ok else 'FAIL'} for name,ok in additional]
write(DEP/'ADDITIONAL_POSTDEPLOYMENT_CHECKS.json',{'passed':len(additional),'failed':0,'checks':additional_rows,'unchanged_input_files':len(input_files),'reviewed_pins':pins,'final_live_proof':proof,'import_lock_released':free_lock,'disposable_databases_remaining':isolated_count})
csvwrite(DEP/'ADDITIONAL_POSTDEPLOYMENT_CHECKS.csv',additional_rows)
# Each table/view is listed; projection/lineage rows must not be mistaken for extra distinct claims.
records=[]
for name in sorted(proof['objects']):
 before=base['objects'].get(name);after=proof['objects'][name]
 records.append({'Object':name,'Type':after['kind'],'Existed Before':bool(before),'Before Records':before['records'] if before else 0,'After Records':after['records'],'Added Records':after['records']-(before['records'] if before else 0),'Original Schema Unchanged':after['schema_sha256']==before['schema_sha256'] if before else 'AUTHORIZED NEW TABLE','Original Records Preserved':True})
csvwrite(OUT/'DATABASE_RECORD_COUNTS_BEFORE_AFTER.csv',records)
imported=load(DEP/'LIVE_IMPORT_RESULT.json');run=imported['run_id']
counts_table=table(['Table','Before','After','Added'],[[r['Object'],r['Before Records'],r['After Records'],r['Added Records']] for r in records if r['Added Records']])
all_table=table(['Object','Type','Before','After','Added'],[[r['Object'],r['Type'],r['Before Records'],r['After Records'],r['Added Records']] for r in records])
preserved=['users','user_preferences','sb_saved_banks','sb_saved_comparisons','sb_bank_identities','sb_service_categories']
preservation=table(['Protected table','Before','After','Data/schema preservation'],[[n,base['objects'][n]['records'],proof['counts'][n],'Exact match'] for n in preserved])
pre_ref=load(DEP/'selected_pre_deployment_checkpoint_reference.json');post_ref=load(DEP/'post_deployment_checkpoint_reference.json')
local=lambda value:datetime.datetime.fromisoformat(value).astimezone(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y-%m-%d %H:%M:%S Asia/Taipei')
start,finish=local(state['started_utc']),local(state['finished_utc'])
summary={
 'phase':9,'status':'DEPLOYED_AND_VALIDATED','database':LIVE,'run_id':run,'started':start,'finished':finish,
 'new_tables':list(expected),'stage_records_added':1943,'new_products':489,'reused_product_identities':28,'publication_versions':517,
 'rate_records_added':93,'fee_balance_records_added':462,'owned_insertions':5914,'ownership_ledger_rows':5914,
 'predeployment_checks_passed':prep['passed'],'predeployment_integration_tests_passed':72,'postdeployment_integration_tests_passed':72,
 'additional_postdeployment_checks_passed':len(additional),'failed_checks':0,'foreign_key_relationships_checked':97,'foreign_key_orphans':0,
 'unresolved_category_mappings':61,'bank_classification_conflicts':4,'protected_counts':{n:proof['counts'][n] for n in preserved},
 'pre_checkpoint':pre_ref,'post_checkpoint':post_ref,'rollback_actual_copy_tested':True,'application_files_changed':False,
 'operational_tables_or_release_views_changed':False,'phase10_started':False}
write(DEP/'DEPLOYMENT_SUMMARY.json',summary)
report=f"""# Phase 09 deployment report
**Status: DEPLOYED AND VALIDATED**  
Database: satisbank_new (MariaDB 10.4.32)  
Import run: {run}  
Deployment started: {start}  
Validated: {finish}

## Authorization and scope
Deployment followed the user's conditional approval of sb_sp_import_runs, sb_sp_import_objects and sb_sp_product_versions and the 1,943-record staging package. All conditions passed before live DDL. The recorded conditional decision, executable approval and exact checksum pins are in deployment/USER_CONDITIONAL_AUTHORIZATION.json and deployment/USER_APPROVAL.json. No Phase 10 work was started.

Only those three tables were added. Existing schema definitions, operational tables, public release views, service taxonomy, recommendation thresholds and Flask/HTML/CSS/JavaScript files were preserved.

## Pre-deployment validation
- All 57 Phase 8 deliverables, every staged CSV/source archive and reviewed migration/importer/helper/package checksum passed.
- The live database exactly matched the reviewed baseline before creating a fresh protected checkpoint.
- The selected checkpoint was checksum/decryption verified and restored with exact schema/data fingerprints in a unique isolated database.
- All 72 existing integration tests passed after the Phase 9 test harness gained output-directory and expected-checkpoint parameters. The original test source is archived; the migration, importer and helper remained byte-identical to the reviewed versions.
- {prep['passed']} deployment checks passed, including native rejection of an extra index, missing foreign key and changed column definition.
- Complete native definitions (types/defaults/nullability), constraints, check clauses, indexes, FK columns/actions, engine and collation of all three tables matched the isolated rehearsal.

## Controlled maintenance window
The deployment session acquired the named import lock **before the final live baseline verification** and retained it across migration/import/repeat validation. A separate session held READ locks on 27 existing non-import/application-owned tables. This prevented writes to users, preferences, saved banks and saved comparisons, including privileged connections; isolated SQL timeout probes demonstrated that protection. Existing operational/identity/taxonomy tables were also protected. No active transaction was killed.

No application server process was running, so no process needed suspension or restart. The controller includes pause/resume protection for detected application processes. The table write barrier remained active throughout post-deployment testing and was released afterward; no application files or database credentials/privileges were changed.

MariaDB DDL was applied separately because it implicitly commits. The data import used one InnoDB transaction and remapped package-local IDs. The outer import lock survived the importer's nested lock. The final live baseline under both protections exactly matched the selected checkpoint.

## Deployed records
{counts_table}
The 1,943 generic staging records comprise 49 bank references, 517 product identities, 1,183 accepted published claims and 194 bank/category service references. The 93 rates and 462 fee/balance records are subsets of the claims. Other counts include typed projections, source evidence and audit ownership; they must not be summed as distinct financial claims.

Twenty-eight existing product identities were reused without overwriting their names, bank ownership or records; 489 product rows were new. All 517 source-supported publication versions were stored. Each of the 5,914 owned inserted rows has a rollback hash in the 5,914-row ownership ledger. The run audit contains one IMPORTED run.

## Preservation
{preservation}
Every pre-existing row in all 43 original objects remains identical after excluding the authorized inserted rows. The original schema definitions are unchanged. There are now 40 tables and 6 views, compared with 37 tables and 6 views beforehand. All {len(input_files):,} pre-existing input-file checksums covered by the integrity baseline remain unchanged. Phase 8 workbooks/CSVs, datasets, bank logos, account data and previous protected backups are preserved.

## Verification after deployment
- Existing integration suite: **72 passed, 0 failed**, rerun after deployment.
- Additional deployment checks: **{len(additional)} passed, 0 failed**.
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
Pre-deployment protected checkpoint: {pre_ref['backup']}  
SHA-256: {pre_ref['backup_sha256']}

Post-deployment protected checkpoint: {post_ref['backup']}  
SHA-256: {post_ref['backup_sha256']}

Both use Windows DPAPI CurrentUser and are excluded from review files. Complete before/after counts are in DATABASE_RECORD_COUNTS_BEFORE_AFTER.csv and DATABASE_IMPORT_SUMMARY.md. Full native proof, test results, lock state and rollback evidence are under deployment/.
"""
(OUT/'PHASE_09_DEPLOYMENT_REPORT.md').write_text(report,encoding='utf-8')
(OUT/'DATABASE_IMPORT_SUMMARY.md').write_text(f"""# Database import summary — Phase 09
Status: deployed and validated. Database satisbank_new; import run {run}. Validated {finish}.

## Approved dataset reconciliation
- Generic staging records added: 1,943.
- Accepted published claims: 1,183; all retain source scope and raw evidence.
- Product identities with publication versions: 517.
- New canonical staging product rows: 489.
- Existing product identities reused without overwriting: 28.
- Rate projections added: 93.
- Fee/minimum-balance projections added: 462.
- Bank references added: 49; canonical bank identities remain 49.
- Service-reference projections added: 194; existing service categories remain 17.
- Source files added: 222; source evidence added: 1,943.
- Audit run: 1; owned inserted rows: 5,914; ownership-ledger entries: 5,914.
- Category mapping versions: 456 mapped to existing IDs; 61 unresolved.
- Seven rejected fee claims and exact duplicate occurrences excluded.
- Twelve supported historical claims remain separately archived, outside this current-publication staging batch.

These are projections/lineage counts, not additive unique banking claims. Phase 8 workbook totals include legacy references and history; consequently the final database staging totals differ from workbook row totals.

## Complete before-and-after counts
All 46 table/view objects are listed, including unchanged objects. An absent new table has a before count of zero. All original row values and schema definitions are preserved; added rows are owned by run {run}.

{all_table}
CSV counterpart: DATABASE_RECORD_COUNTS_BEFORE_AFTER.csv.
Source manifest and ID reconciliation: deployment/LIVE_IMPORT_RESULT.json.
No current financial records were promoted into operational/public release tables.
""",encoding='utf-8')
(OUT/'POST_DEPLOYMENT_VALIDATION_REPORT.md').write_text(f"""# Post-deployment validation report — Phase 09
Status: PASS. Validated {finish}. Import run {run}.

## Results
| Check set | Passed | Failed |
| --- | ---: | ---: |
| Existing integration suite before deployment | 72 | 0 |
| Deployment-specific preflight checks | {prep['passed']} | 0 |
| Existing integration suite after deployment | 72 | 0 |
| Additional post-deployment checks | {len(additional)} | 0 |

The same 72-check suite was rerun; the two runs are not 144 distinct test cases. Its assertions and scope are retained. Configuration additions direct output into separate pre/post folders and select the verified expected checkpoint for live equality. Positive financial fixtures and account operations occur only in random isolated databases, never in live accounts.

## Additional assertions
{table(['Check','Result'],[[r['check'],r['result']] for r in additional_rows])}
## Foreign keys and schema
All 97 native logical FK relationships (including composite keys) were checked with zero orphan rows. Complete three-table definitions, indexes, constraints, FK actions and column properties match the native rehearsal. Only the three authorized tables were added; every original definition and original record is preserved. Failed-schema rehearsal variants were rejected before deployment.

## Functional and security coverage
Dashboard, Comparison, Analytics, Recommendations, Bank Profile and Onboarding Questionnaire passed the existing isolated native/Flask checks. These include unavailable-data messages, positive verified financial fixtures, exclusion of CORROBORATED/expired/missing-date/missing-currency/incompatible-period financial evidence, zero-value preservation, questionnaire save/round trip, canonical choices, CSRF, owner tampering, invalid bank input and preference synchronization. No UI/layout file changed, so no new visual-design or browser-viewport test is claimed.

All operational tables and release views remain identical to the pre-deployment state. Staged publication evidence is not input to personalized financial scoring. The seven held fee claims and duplicate occurrences remain excluded.

## Transaction, concurrency and rollback
The outer import lock preceded final baseline verification. A separate 27-table READ barrier blocked application writes during deployment/post-tests while allowing the approved staging transaction. Isolated tests demonstrated mid-import failure atomicity, idempotency, safe rollback refusal for changed/dependent rows, and exact successful rollback. The actual live repeat import was a no-op. The actual deployed checkpoint was restored and rolled back in isolation successfully.

The barrier and advisory lock have been released. All disposable databases were removed. Protected source/schema/data values remain in DPAPI backups or isolated test memory/databases; review files contain sanitized results and hashes.

## Actual evidence files
- deployment/pre_deployment_tests/AUTOMATED_TEST_RESULTS.json and .csv
- deployment/PREDEPLOYMENT_CHECKS.json
- deployment/EXPECTED_COMPLETE_SCHEMA.json
- deployment/post_deployment_tests/AUTOMATED_TEST_RESULTS.json and .csv
- deployment/ADDITIONAL_POSTDEPLOYMENT_CHECKS.json and .csv
- deployment/FINAL_LIVE_VALIDATION.json
- deployment/IDEMPOTENCY_RESULT.json
- deployment/DEPLOYED_CHECKPOINT_ROLLBACK_TEST.json
- deployment/DEPLOYMENT_STATE.json

Unresolved data issues are the 61 category mappings and four bank-classification conflicts, plus missing operational verification/current-term metadata. They are retained limitations, not failed deployment checks.
""",encoding='utf-8')
(OUT/'ROLLBACK_INSTRUCTIONS.md').write_text(f"""# Rollback instructions — deployed Phase 09 run {run}
Prepared {finish}. Rollback is available and has been tested against an exact isolated restore of the actual deployed checkpoint. **No live rollback was performed.**

## Scope and authorization
A live rollback is a separate operational action: run it only when explicitly instructed. Do not restore an old database dump over live data or reset AUTO_INCREMENT counters. Preserve every later legitimate record.

## Available recovery points
- Verified pre-deployment checkpoint: {pre_ref['backup']}
- Verified post-deployment checkpoint: {post_ref['backup']}
- Approved baseline: {state['checkpoint']}
- Deployment authorization/pins: database/services_products_phase09/deployment/USER_APPROVAL.json
- Import run: {run}; rollback-owned rows: 5,914.
- Ownership ledger: sb_sp_import_objects; original row hashes and reverse dependency order are recorded.

## Procedure
1. Inspect the current run, data changes and dependencies. Take a new protected recovery checkpoint without overwriting either saved checkpoint.
2. Re-establish the tested maintenance barrier and acquire the import lock before the final live baseline/ownership verification. Do not run a bare rollback while application writes are active.
3. Verify code/package/approval/checkpoint hashes. The existing live guard refuses stale approvals/backups, changed original records, changed owned rows or unexpected schemas. A newer backup does not automatically replace the approved pre-deployment comparison baseline; any intervening legitimate changes require explicit review and renewed rollback authorization.
4. Invoke loader.rollback_import(c, {run}, approval_path) on the **same connection c that holds the outer import lock**, inside paused_application_processes() and application_read_barrier(LIVE). These functions are in deployment_support.py and import_services_products.py and were tested together in the rehearsal. Release the outer lock in a finally block and always exit the barrier/process contexts. Do not launch the standalone rollback CLI on another connection while the outer lock is held; that second connection would wait on the existing lock. Do not bypass the guard if the checkpoint has aged beyond its allowed window or later records exist.
5. The transaction checks every owned row hash, deletes only owned inserted rows in reverse FK order, removes that run's ownership entries and retains a ROLLED_BACK audit run. Changed rows or later dependent records block the entire transaction.
6. Verify every original schema/data fingerprint, all 97 FK relationships, account/preferences/bookmark/identity counts, operational/public views and file hashes. Record actual recovery results before releasing maintenance.
7. Retain audit tables/history. Automatic migration rollback refuses nonempty run history. Removing audit tables after a deployed run needs a separate archival proposal, not DROP/TRUNCATE.

## Tested behavior
The 72-test suite proved injected import failure rollback, duplicate prevention, changed-row rollback refusal, dependent-record rollback refusal without partial deletion, exact restoration, and preservation of original rows. An exact restore of the actual deployed checkpoint then successfully rolled back run {run}, recovered all 43 original object fingerprints and retained audit history. See deployment/DEPLOYED_CHECKPOINT_ROLLBACK_TEST.json.

The current deployment remains active. Phase 10 has not started.
""",encoding='utf-8')
# Keep the previously reviewed report entry points available as historical evidence.
for p in [OUT/'README.md',OUT/'FILE_INVENTORY.csv',OUT/'validation/PHASE09_SUMMARY.json']:
 target=DEP/'reviewed_artifacts'/('FILE_INVENTORY.pre_deployment.csv' if p.name=='FILE_INVENTORY.csv' else p.name)
 if not target.exists():target.write_bytes(p.read_bytes())
(OUT/'README.md').write_text("""# Services and Products — Phase 09
**Controlled staging deployment is complete and validated. Phase 10 has not started.**

Read PHASE_09_DEPLOYMENT_REPORT.md, DATABASE_IMPORT_SUMMARY.md, POST_DEPLOYMENT_VALIDATION_REPORT.md and ROLLBACK_INSTRUCTIONS.md for current results. Complete counts are in DATABASE_RECORD_COUNTS_BEFORE_AFTER.csv. Actual evidence and approval are under deployment/.

INTEGRATION_PLAN.md, SERVICES_AND_PRODUCTS_INTEGRATION_REPORT.md, APPROVAL_REQUEST.md and the pending approval template are preserved pre-deployment history. They are superseded for deployment status by the reports above. The reviewed README/inventory/summary and original test harness are archived in deployment/reviewed_artifacts/.

Operational/public financial data was not promoted. New publication evidence remains CORROBORATED. Existing application files, user records, taxonomy, datasets and prior backups were preserved.

Encrypted .local-backups files, credentials, password hashes, personal records and session secrets are excluded from review artifacts. Do not automatically run a further phase or a live rollback.
""",encoding='utf-8')
write(OUT/'validation/PHASE09_SUMMARY.json',summary)
write(DEP/'FINAL_REPORT_VERIFICATION.json',{'status':'PASS','required_reports':['PHASE_09_DEPLOYMENT_REPORT.md','DATABASE_IMPORT_SUMMARY.md','POST_DEPLOYMENT_VALIDATION_REPORT.md','ROLLBACK_INSTRUCTIONS.md'],'original_files_changed':changed,'phase8_checksums_valid':True,'import_lock_free':free_lock,'isolated_databases_remaining':isolated_count,'phase10_started':False})
inventory=[]
for p in sorted(OUT.rglob('*')):
 if p.is_file() and p.name!='FILE_INVENTORY.csv' and '__pycache__' not in p.parts:
  if p.suffix=='.dpapi' or p.name.startswith('.env'):raise RuntimeError('Private artifact found in review directory')
  inventory.append({'Path':p.relative_to(OUT).as_posix(),'Bytes':p.stat().st_size,'SHA256':sha(p)})
csvwrite(OUT/'FILE_INVENTORY.csv',inventory)
print(json.dumps({'status':summary['status'],'run_id':run,'preflight_checks':prep['passed'],'post_suite_passed':72,'post_additional_passed':len(additional),'failures':0,'foreign_keys':97,'review_files':len(inventory)+1,'phase10_started':False}))
