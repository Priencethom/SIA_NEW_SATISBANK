"""Conditional Phase 9 deployment. --prepare never changes live schema or records."""
import argparse,datetime,json,os,sys,time,traceback
from pathlib import Path
from common import APP,OUT,LIVE,TEST_PREFIX,connect,query,scalar,fingerprint,quote,sha,write,readonly
import import_services_products as loader
from deployment_support import DEP,LOCK,APP_WRITES,load,stamp,checked_pins,fresh_checkpoint,restored_checkpoint,schema_snapshot,require_schema,acquire,release,application_read_barrier,paused_application_processes,verify_delta,run_existing_tests
CHECKS=[]
def check(name,ok,detail=None):
 CHECKS.append({'check':name,'result':'PASS' if ok else 'FAIL','detail':detail})
 write(DEP/'PREDEPLOYMENT_CHECKS.json',{'passed':sum(r['result']=='PASS' for r in CHECKS),'failed':sum(r['result']=='FAIL' for r in CHECKS),'checks':CHECKS})
 if not ok:raise RuntimeError(name)
def expect_schema_rejection(c,expected):
 try:require_schema(c,expected)
 except RuntimeError:return True
 return False
def prepare():
 DEP.mkdir(parents=True,exist_ok=True)
 if (DEP/'DEPLOYMENT_STATE.json').exists() and load(DEP/'DEPLOYMENT_STATE.json').get('live_changes_started'):raise RuntimeError('A deployment already started; inspect its recorded state before preparing again')
 pins=checked_pins();check('Reviewed migration/importer/helper/package and all Phase 8 checksums match',True,pins)
 old=load(OUT/'validation/integrity_baseline.json')
 with connect() as c:
  readonly(c);actual=fingerprint(c);c.rollback()
 check('Live schemas and records match reviewed baseline exactly',actual==old['objects'])
 protected={'users':8,'user_preferences':2,'sb_saved_banks':2,'sb_saved_comparisons':1,'sb_bank_identities':49,'sb_service_categories':17}
 check('All required preserved record counts match',all(actual[n]['records']==count for n,count in protected.items()),protected)
 tests=load(DEP/'pre_deployment_tests/AUTOMATED_TEST_RESULTS.json')
 check('All 72 integration checks rerun after test-output configuration changes',tests['passed']==72 and tests['failed']==0)
 # Review artifacts remain unchanged except the intentionally configured/retested test harness.
 import csv
 with (OUT/'FILE_INVENTORY.csv').open(encoding='utf-8',newline='') as f:inventory=list(csv.DictReader(f))
 differences=[r['Path'] for r in inventory if sha(OUT/r['Path'])!=r['SHA256']]
 check('No unexplained changes in reviewed artifacts',set(differences)<= {'scripts/test_integration.py'},differences)
 archived=DEP/'reviewed_artifacts/test_integration.py'
 recorded=next(r['SHA256'] for r in inventory if r['Path']=='scripts/test_integration.py')
 check('Original test harness retained with reviewed checksum',sha(archived)==recorded)
 checkpoint=fresh_checkpoint('selected_pre_deployment');base=load(checkpoint)
 check('Fresh protected checkpoint matches reviewed data/schema',base['objects']==old['objects'])
 check('Fresh protected checkpoint checksum verified',sha(APP/base['backup'])==base['backup_sha256'])
 expected=None
 with restored_checkpoint(checkpoint) as name,connect(name) as c:
  check('Selected checkpoint restores exactly in an isolated database',fingerprint(c)==base['objects'])
  loader.migrate(c);expected=schema_snapshot(c)
  check('Complete native definitions, indexes, checks and FKs captured for all three tables',set(expected)==set(loader.NEW_TABLES))
  write(DEP/'EXPECTED_COMPLETE_SCHEMA.json',expected)
  with c.cursor() as q:q.execute('CREATE INDEX sp9_negative_extra_index ON sb_sp_product_versions(source_key)')
  check('Unexpected index is rejected',expect_schema_rejection(c,expected))
  with c.cursor() as q:q.execute('DROP INDEX sp9_negative_extra_index ON sb_sp_product_versions')
  fk=query(c,"SELECT constraint_name FROM information_schema.key_column_usage WHERE table_schema=DATABASE() AND table_name='sb_sp_product_versions' AND referenced_table_name='sb_service_categories'")[0][0]
  with c.cursor() as q:q.execute('ALTER TABLE sb_sp_product_versions DROP FOREIGN KEY '+quote(fk))
  check('Missing foreign key is rejected',expect_schema_rejection(c,expected))
  loader.rollback_migration(c);loader.migrate(c)
  with c.cursor() as q:q.execute('ALTER TABLE sb_sp_product_versions MODIFY source_key VARCHAR(254) NOT NULL')
  check('Changed complete column definition is rejected',expect_schema_rejection(c,expected))
  loader.rollback_migration(c)
  acquire(c)
  try:
   check('Import lock held before final isolated baseline check',scalar(c,'SELECT IS_USED_LOCK(%s)',(LOCK,))==scalar(c,'SELECT CONNECTION_ID()'))
   with application_read_barrier(name) as barrier:
    check('Application-owned write tables are protected by READ locks',APP_WRITES<=set(barrier['protected_tables']),barrier)
    check('Final baseline under locks is exact',fingerprint(c)==base['objects'])
    for table in sorted(APP_WRITES):
     blocked=False
     with connect(name) as probe:
      with probe.cursor() as q:
       q.execute('SET SESSION lock_wait_timeout=1')
       first=query(c,'SHOW COLUMNS FROM '+quote(table))[0][0]
       try:q.execute('UPDATE '+quote(table)+' SET '+quote(first)+'='+quote(first)+' WHERE 1=0')
       except Exception as error:
        if getattr(error,'errno',None)==1205:blocked=True
        else:raise
      probe.rollback()
     check('Concurrent writer blocked on '+table,blocked)
    loader.migrate(c)
    check('Migration succeeds under application write protection',schema_snapshot(c)==expected)
    result=loader.import_package(c)
    check('Approved staging import succeeds under write protection',result['status']=='IMPORTED')
    check('Outer import lock survives nested importer lock',scalar(c,'SELECT IS_USED_LOCK(%s)',(LOCK,))==scalar(c,'SELECT CONNECTION_ID()'))
    proof=verify_delta(c,base,expected,result['run_id'])
    check('Rehearsal satisfies complete preservation/count/FK/release checks',proof['original_records_preserved'])
    write(DEP/'REHEARSAL_RESULT.json',{'import':result,'validation':proof})
    before=fingerprint(c);repeat=loader.import_package(c)
    check('Repeat import under write barrier is an exact no-op',repeat['status']=='ALREADY_IMPORTED' and fingerprint(c)==before)
    loader.rollback_import(c,result['run_id'])
    after=fingerprint(c)
    check('Rollback succeeds under the same write protection',all(after[n]==v for n,v in base['objects'].items()))
  finally:release(c)
 # A conditional user decision becomes executable only after all preparation checks passed.
 authorization=load(DEP/'USER_CONDITIONAL_AUTHORIZATION.json')
 if authorization.get('decision')!='CONDITIONALLY_APPROVED_BY_USER':raise PermissionError('Conditional user authorization is absent')
 approval={**load(OUT/'LIVE_APPROVAL_TEMPLATE.json'),'decision':'APPROVED_BY_USER',
 'baseline_file':checkpoint.relative_to(APP).as_posix(),'baseline_sha256':sha(checkpoint),'backup_sha256':base['backup_sha256'],
 'user_approval_reference':authorization['user_approval_reference'],'conditions_status':'PREDEPLOYMENT_CHECKS_PASSED',
 'deployment_scripts':{p.name:sha(p) for p in [Path(__file__),Path(__file__).with_name('deployment_support.py'),Path(__file__).with_name('test_integration.py')]},
 'expected_complete_schema_sha256':sha(DEP/'EXPECTED_COMPLETE_SCHEMA.json'),
 'prepared_utc':stamp()}
 write(DEP/'USER_APPROVAL.json',approval)
 write(DEP/'PREPARATION_RESULT.json',{'status':'READY_FOR_CONTROLLED_DEPLOYMENT','checks_passed':len(CHECKS),'checkpoint':checkpoint.relative_to(APP).as_posix(),'approval_sha256':sha(DEP/'USER_APPROVAL.json'),'pins':pins})
 print(json.dumps({'status':'READY_FOR_CONTROLLED_DEPLOYMENT','checks_passed':len(CHECKS),'live_changes':False}),flush=True)
def deploy():
 approval_path=DEP/'USER_APPROVAL.json';approval=load(approval_path)
 prep=load(DEP/'PREPARATION_RESULT.json')
 if prep['status']!='READY_FOR_CONTROLLED_DEPLOYMENT' or sha(approval_path)!=prep['approval_sha256']:raise RuntimeError('Preparation/approval artifacts changed')
 if (DEP/'DEPLOYMENT_STATE.json').exists() and load(DEP/'DEPLOYMENT_STATE.json').get('live_changes_started'):raise RuntimeError('Deployment state exists; do not restart deployment blindly')
 for name,h in approval['deployment_scripts'].items():
  if sha(OUT/'scripts'/name)!=h:raise RuntimeError('A tested deployment script changed')
 checked_pins()
 checkpoint=APP/approval['baseline_file'];base=load(checkpoint);expected=load(DEP/'EXPECTED_COMPLETE_SCHEMA.json')
 if sha(DEP/'EXPECTED_COMPLETE_SCHEMA.json')!=approval['expected_complete_schema_sha256']:raise RuntimeError('Expected schema evidence changed')
 state={'status':'ENTERING_CONTROLLED_MAINTENANCE','live_changes_started':False,'started_utc':stamp(),'checkpoint':approval['baseline_file'],'approval_sha256':sha(approval_path)}
 write(DEP/'DEPLOYMENT_STATE.json',state)
 with connect() as c:
  acquire(c)
  held=True
  try:
   with paused_application_processes() as paused:
    # No in-flight application transaction is killed or discarded.
    active=scalar(c,'SELECT COUNT(*) FROM information_schema.innodb_trx WHERE trx_mysql_thread_id<>CONNECTION_ID()')
    if active:raise RuntimeError('An active transaction must finish before deployment')
    with application_read_barrier(LIVE) as barrier:
     state.update(paused_application_pids=paused,write_barrier=barrier,import_lock_connection_id=scalar(c,'SELECT CONNECTION_ID()'))
     if fingerprint(c)!=base['objects']:raise RuntimeError('Material baseline difference under the import lock/write barrier')
     loader.guard(c,approval_path)
     state.update(status='FINAL_PREDEPLOYMENT_CHECKS_PASSED',final_baseline_verified_utc=stamp(),import_lock_verified_before_final_baseline=True)
     write(DEP/'DEPLOYMENT_STATE.json',state)
     # Revalidate all input pins directly before the approved DDL.
     checked_pins()
     state.update(status='APPLYING_APPROVED_MIGRATION',live_changes_started=True);write(DEP/'DEPLOYMENT_STATE.json',state)
     state['migration_result']=loader.migrate(c,approval_path)
     require_schema(c,expected)
     state.update(status='IMPORTING_APPROVED_STAGING');write(DEP/'DEPLOYMENT_STATE.json',state)
     result=loader.import_package(c,approval_path)
     write(DEP/'LIVE_IMPORT_RESULT.json',result);state['run_id']=result['run_id']
     proof=verify_delta(c,base,expected,result['run_id']);write(DEP/'POST_IMPORT_VALIDATION.json',proof)
     before=fingerprint(c);again=loader.import_package(c,approval_path)
     if again['status']!='ALREADY_IMPORTED' or fingerprint(c)!=before:raise RuntimeError('Live repeat-import check was not a no-op')
     write(DEP/'IDEMPOTENCY_RESULT.json',{'status':again['status'],'records_schema_and_audit_unchanged':True})
     state.update(status='DEPLOYED_RUNNING_POSTDEPLOYMENT_CHECKS',live_repeat_import='ALREADY_IMPORTED');write(DEP/'DEPLOYMENT_STATE.json',state)
     # Keep the application READ barrier throughout post-tests. Release the advisory
     # lock so isolated test imports can acquire it on their own test connections.
     release(c);held=False
     postcheckpoint=fresh_checkpoint('post_deployment')
     posttests=run_existing_tests(DEP/'post_deployment_tests',postcheckpoint)
     state['post_tests_passed']=posttests['passed'];state['post_tests_failed']=posttests['failed']
     with restored_checkpoint(postcheckpoint) as name,connect(name) as restored:
      require_schema(restored,expected)
      loader.rollback_import(restored,result['run_id'])
      reverted=fingerprint(restored)
      if not all(reverted[n]==v for n,v in base['objects'].items()):raise RuntimeError('Rollback of the actual deployed checkpoint failed')
      write(DEP/'DEPLOYED_CHECKPOINT_ROLLBACK_TEST.json',{'restored_exact_post_deployment_checkpoint':True,'rollback_tested_only_in_isolated_database':True,'all_original_data_and_schema_restored':True,'rolled_back_run_id':result['run_id'],'audit_history_retained':True})
     final=verify_delta(c,base,expected,result['run_id']);write(DEP/'FINAL_LIVE_VALIDATION.json',final)
     state.update(status='DEPLOYED_AND_VALIDATED',finished_utc=stamp(),rollback_available_and_tested=True,post_checkpoint=postcheckpoint.relative_to(APP).as_posix())
     write(DEP/'DEPLOYMENT_STATE.json',state)
    state['application_write_barrier_released']=True
   state['paused_application_processes_resumed']=True
  finally:
   if held:release(c)
 write(DEP/'DEPLOYMENT_STATE.json',state)
 print(json.dumps({'status':state['status'],'run_id':state['run_id'],'post_tests_passed':state['post_tests_passed'],'post_tests_failed':state['post_tests_failed'],'application_write_protection_released':True}),flush=True)
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['prepare','deploy']);args=parser.parse_args()
 try:
  if args.mode=='prepare':prepare()
  else:deploy()
 except Exception as e:
  write(DEP/('PREPARATION_FAILURE.json' if args.mode=='prepare' else 'DEPLOYMENT_FAILURE.json'),
   {'status':'STOPPED','error_type':type(e).__name__,'database_error_code':getattr(e,'errno',None),
    'message':str(e) if isinstance(e,(RuntimeError,PermissionError,AssertionError)) else 'Database/tool exception; source values withheld',
    'frames':[(Path(f.filename).name,f.lineno,f.name) for f in traceback.extract_tb(e.__traceback__)] if False else [],
    'time':stamp()})
  print(json.dumps({'status':'STOPPED','error_type':type(e).__name__,'database_error_code':getattr(e,'errno',None)}))
  raise SystemExit(1)
