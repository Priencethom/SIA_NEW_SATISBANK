"""Isolated backup/restore/migration/rollback and real MariaDB constraint tests."""
from common import *
from migrate import apply,rollback,INVENTORY,MIG
import secrets
RESULTS=[]
def result(name,passed,detail=''):
 RESULTS.append(dict(check=name,passed=bool(passed),detail=detail))
 if not passed:raise AssertionError(name+': '+detail)
def reject(cur,name,sql,args=(),allowed=(1452,1062,4025,1048,1264,1366)):
 try:cur.execute(sql,args)
 except mysql.connector.Error as e:
  result(name,e.errno in allowed,'Rejected with MariaDB error '+str(e.errno));return
 raise AssertionError(name+': invalid record unexpectedly accepted')
def run():
 admin=connection(False);testname='sb_phase3_test_'+secrets.token_hex(6);conn=None
 try:
  c=admin.cursor();c.execute('CREATE DATABASE '+quote(testname)+' CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci');c.close()
  conn=connection(testname);execute_sql(conn,BACKUP);conn.commit()
  baseline=json.loads(BASELINE.read_text())['existing_tables']
  result('Full protected backup restores original schema and all records',fingerprint(conn)==baseline)
  result('Additive migration applies',apply(conn)=='APPLIED')
  result('Migration is idempotent',apply(conn)=='ALREADY_APPLIED')
  result('Original tables preserved by isolated migration',fingerprint(conn,['users','user_preferences'])==baseline)
  conn.rollback();conn.start_transaction();q=conn.cursor()
  def insert(table,**values):
   cols=list(values);q.execute('INSERT INTO '+table+' ('+','.join(cols)+') VALUES ('+','.join(['%s']*len(cols))+')',tuple(values[k] for k in cols));return q.lastrowid
  digest='a'*64;path='fixtures/academic_test_only.csv'
  sf=insert('sb_source_files',source_file=path,source_sha256=digest,source_kind='CSV',observed_at='2026-11-27 00:00:00')
  insert('sb_dataset_registry',dataset_id='fixture',source_path=path,source_sha256=digest,readiness_status='NEEDS VERIFICATION',data_class='BANKING',manifest_sha256=digest)
  batch=insert('sb_import_batches',dataset_id='fixture',readiness_status='NEEDS VERIFICATION',data_class='BANKING',target_layer='STAGING',idempotency_key='fixture-banking')
  row=1
  def stage(entity):
   nonlocal row
   row+=1
   return insert('sb_stage_records',batch_id=batch,dataset_id='fixture',data_class='BANKING',entity_type=entity,source_file_id=sf,source_file=path,source_row=row,source_sha256=digest,record_key='fixture-'+str(row),raw_payload='{"fixture_only":true}')
  insert('sb_bank_identities',bank_id='SB-998',official_name='FIXTURE BANK A')
  insert('sb_bank_identities',bank_id='SB-999',official_name='FIXTURE BANK B')
  insert('sb_legacy_bank_crosswalk',legacy_bank_id='fixture-unresolved',legacy_bank_name='FIXTURE unresolved')
  q.execute("SELECT bank_id,mapping_status FROM sb_legacy_bank_crosswalk WHERE legacy_bank_id='fixture-unresolved'");result('Unresolved legacy relationship remains NULL',q.fetchone()==(None,'UNRESOLVED'))
  reject(q,'Unresolved legacy mapping cannot fabricate canonical relationship',"INSERT INTO sb_legacy_bank_crosswalk(legacy_bank_id,legacy_bank_name,bank_id) VALUES ('invalid','FIXTURE','SB-998')")
  reject(q,'Invalid bank FK rejected',"INSERT INTO sb_legacy_bank_crosswalk(legacy_bank_id,legacy_bank_name,bank_id,mapping_status) VALUES ('orphan','FIXTURE','SB-997','RESOLVED')")
  insert('sb_dataset_registry',dataset_id='quarantine',source_path='fixture-quarantine',source_sha256=digest,readiness_status='QUARANTINED',data_class='QUARANTINED',manifest_sha256=digest)
  reject(q,'Quarantined dataset import is rejected',"INSERT INTO sb_import_batches(dataset_id,readiness_status,data_class,target_layer,idempotency_key) VALUES ('quarantine','QUARANTINED','QUARANTINED','STAGING','invalid-q')")
  reject(q,'Readiness cannot be forged against dataset registry',"INSERT INTO sb_import_batches(dataset_id,readiness_status,data_class,target_layer,idempotency_key) VALUES ('fixture','READY FOR IMPORT','BANKING','STAGING','invalid-ready')")
  reject(q,'Raw lineage hash mismatch rejected',"INSERT INTO sb_stage_records(batch_id,dataset_id,data_class,entity_type,source_file_id,source_file,source_row,source_sha256,record_key,raw_payload) VALUES (%s,'fixture','BANKING','BANK',%s,%s,900,%s,'invalid','{}')",(batch,sf,path,'b'*64))
  insert('sb_service_categories',service_id='SVC_FIXTURE',service_code='FIXTURE',service_name='Fixture category',taxonomy_version='test')
  reject(q,'Invalid service alias FK rejected',"INSERT INTO sb_service_aliases(alias_normalized,service_id,mapping_basis) VALUES ('fixture-invalid','SVC_ABSENT','test')")
  pstage=stage('PRODUCT');insert('sb_stage_products',stage_id=pstage,product_id='FIXTURE-P1',bank_id='SB-998',product_name='Fixture product')
  rstage=stage('RATE')
  reject(q,'Product-to-bank mismatch in staged rate rejected',"INSERT INTO sb_stage_rates(stage_id,rate_id,bank_id,product_id,scope_type,product_mapping_status) VALUES (%s,'FIXTURE-BAD','SB-999','FIXTURE-P1','PRODUCT','EXISTING_VALID')",(rstage,))
  insert('sb_stage_rates',stage_id=rstage,rate_id='FIXTURE-R1',bank_id='SB-998',scope_type='UNRESOLVED',published_rate_raw='Unknown')
  fstage=stage('FEE');insert('sb_stage_fees',stage_id=fstage,fee_id='FIXTURE-F1',bank_id='SB-998',disclosure_status='UNDISCLOSED',fee_schedule_raw='Not disclosed')
  q.execute('SELECT fee_amount,maintaining_balance FROM sb_stage_fees WHERE stage_id=%s',(fstage,));result('Undisclosed fee and balance stay NULL',q.fetchone()==(None,None))
  reject(q,'Undisclosed fee cannot be silently zero',"UPDATE sb_stage_fees SET fee_amount=0 WHERE stage_id=%s",(fstage,))
  wrongstage=stage('BANK');reject(q,'Wrong staging subtype rejected',"INSERT INTO sb_stage_branch_candidates(stage_id,candidate_id) VALUES (%s,'FIXTURE-WRONG')",(wrongstage,))
  bstage=stage('BRANCH');insert('sb_stage_branch_candidates',stage_id=bstage,candidate_id='FIXTURE-B1',bank_id='SB-998')
  q.execute('SELECT latitude,longitude,current_operating_status FROM sb_stage_branch_candidates WHERE stage_id=%s',(bstage,));result('Unverified branch supports missing coordinates and unknown operation',q.fetchone()==(None,None,'UNKNOWN'))
  reject(q,'Out-of-range staging coordinates rejected',"UPDATE sb_stage_branch_candidates SET latitude=95,longitude=120 WHERE stage_id=%s",(bstage,))
  def evidence(scope,status='VERIFIED',end='2099-12-31'):
   return insert('sb_source_evidence',source_url='https://example.invalid/fixture-only',subject_bank_id='SB-998',evidence_scope=scope,verification_status=status,evidence_summary='ISOLATED TEST FIXTURE ONLY',reviewed_by='fixture',verified_on='2020-01-01',valid_until=end)
  bankproof=evidence('CURRENT_BANK_OPERATION');locator=evidence('LOCATOR_LISTING');closure=evidence('DATED_CLOSURE');branchproof=evidence('CURRENT_BRANCH_OPERATION');coordproof=evidence('COORDINATES')
  reject(q,'Unknown bank cannot become operational',"INSERT INTO sb_operational_banks(bank_id,verified_on,valid_until,evidence_id) VALUES ('SB-998','2020-01-01','2099-12-31',%s)",(bankproof,))
  q.execute("UPDATE sb_bank_identities SET current_operating_status='CONFIRMED_ACTIVE' WHERE bank_id='SB-998'")
  reject(q,'Locator evidence cannot verify bank operation',"INSERT INTO sb_operational_banks(bank_id,verified_on,valid_until,evidence_id) VALUES ('SB-998','2020-01-01','2099-12-31',%s)",(locator,))
  q.execute("UPDATE sb_bank_identities SET current_operating_status='CONFIRMED_ACTIVE' WHERE bank_id='SB-999'")
  reject(q,'Current-operation proof cannot be reused for another bank',"INSERT INTO sb_operational_banks(bank_id,verified_on,valid_until,evidence_id) VALUES ('SB-999','2020-01-01','2099-12-31',%s)",(bankproof,))
  insert('sb_operational_banks',bank_id='SB-998',verified_on='2020-01-01',valid_until='2099-12-31',evidence_id=bankproof)
  insert('sb_localities',lgu_id='FIXTURE-LGU',locality_name='FIXTURE LOCALITY',locality_type='MUNICIPALITY')
  branchcols="candidate_stage_id,bank_id,lgu_id,branch_name,street_address,facility_type,verified_on,valid_until,evidence_id"
  branchargs=(bstage,'SB-998','FIXTURE-LGU','FIXTURE BRANCH','TEST ADDRESS','BRANCH','2020-01-01','2099-12-31')
  reject(q,'Historical closure cannot verify current branch operation','INSERT INTO sb_operational_branches('+branchcols+') VALUES ('+','.join(['%s']*9)+')',branchargs+(closure,))
  reject(q,'Locator listing cannot verify current branch operation','INSERT INTO sb_operational_branches('+branchcols+') VALUES ('+','.join(['%s']*9)+')',branchargs+(locator,))
  branch=insert('sb_operational_branches',candidate_stage_id=bstage,bank_id='SB-998',lgu_id='FIXTURE-LGU',branch_name='FIXTURE BRANCH',street_address='TEST ADDRESS',facility_type='BRANCH',verified_on='2020-01-01',valid_until='2099-12-31',evidence_id=branchproof)
  reject(q,'Map release without verified coordinates rejected',"UPDATE sb_operational_branches SET map_release='APPROVED' WHERE branch_id=%s",(branch,))
  q.execute('SELECT COUNT(*) FROM sb_confirmed_map_locations');result('Missing-coordinate fixture never appears on confirmed map',q.fetchone()[0]==0)
  q.execute("UPDATE sb_operational_branches SET latitude=16.0,longitude=120.0,coordinate_status='VERIFIED',coordinate_evidence_id=%s,map_release='APPROVED' WHERE branch_id=%s",(coordproof,branch))
  q.execute('SELECT COUNT(*) FROM sb_confirmed_map_locations');result('Fully qualified isolated fixture appears on release view',q.fetchone()[0]==1)
  q.execute("UPDATE sb_source_evidence SET valid_until='2020-12-31' WHERE evidence_id=%s",(coordproof,));q.execute('SELECT COUNT(*) FROM sb_confirmed_map_locations');result('Expired coordinate evidence removes map eligibility',q.fetchone()[0]==0)
  q.execute('SELECT id FROM users ORDER BY id LIMIT 1');uid=q.fetchone()[0]
  insert('sb_saved_banks',user_id=uid,bank_id='SB-998');reject(q,'Duplicate user/bank save rejected','INSERT INTO sb_saved_banks(user_id,bank_id) VALUES (%s,%s)',(uid,'SB-998'))
  insert('sb_onboarding_option_mappings',question_code='Q3',original_value='Unsupported fixture',mapping_status='UNSUPPORTED',target_kind='SERVICE')
  reject(q,'Unsupported option cannot acquire forced service mapping',"UPDATE sb_onboarding_option_mappings SET service_id='SVC_FIXTURE' WHERE original_value='Unsupported fixture'")
  reject(q,'Importance weight outside 1–5 rejected',"INSERT INTO sb_onboarding_option_mappings(question_code,original_value,mapping_status,target_kind,canonical_value,importance_weight) VALUES ('Q5','fixture-invalid','RESOLVED','IMPORTANCE','FIXTURE_6',6)")
  insert('sb_dataset_registry',dataset_id='demo',source_path='fixture-demo',source_sha256=digest,readiness_status='DEMO ONLY',data_class='SYNTHETIC',manifest_sha256=digest)
  demobatch=insert('sb_import_batches',dataset_id='demo',readiness_status='DEMO ONLY',data_class='SYNTHETIC',target_layer='DEMO',idempotency_key='fixture-demo')
  reject(q,'Synthetic cannot use operational banking staging',"INSERT INTO sb_stage_records(batch_id,dataset_id,data_class,entity_type,source_file_id,source_file,source_row,source_sha256,record_key,raw_payload) VALUES (%s,'demo','SYNTHETIC','BANK',%s,%s,800,%s,'bad-demo','{}')",(demobatch,sf,path,digest))
  insert('sb_demo_responses',respondent_id='FIXTURE-SIM',batch_id=demobatch,raw_payload='{}',source_file_id=sf,source_file=path,source_row=801,source_sha256=digest,bank_id='SB-998')
  reject(q,'Demo label cannot become genuine research',"UPDATE sb_demo_responses SET data_label='GENUINE' WHERE respondent_id='FIXTURE-SIM'")
  q.execute('SELECT COUNT(*) FROM sb_public_products');result('Synthetic response does not create verified products/analytics',q.fetchone()[0]==0)
  try:
   rollback(conn)
  except RuntimeError:
   result('Rollback refuses populated Phase 3 tables',True)
  else:raise AssertionError('Rollback must refuse populated fixture tables')
  q.close();conn.rollback()
  result('Existing records unchanged after all fixture tests',fingerprint(conn,['users','user_preferences'])==baseline)
  result('Rollback drops only empty Phase 3 objects',rollback(conn)=='ROLLED_BACK_EMPTY_SCHEMA')
  result('Rollback restores original database object/data fingerprints',fingerprint(conn)==baseline)
  result('Migration reapplies after tested rollback',apply(conn)=='APPLIED')
  result('Reapply still preserves authentication tables',fingerprint(conn,['users','user_preferences'])==baseline)
  rollback(conn)
  return testname
 finally:
  if conn:conn.close()
  if not re.fullmatch(r'sb_phase3_test_[0-9a-f]{12}',testname):raise RuntimeError('Unsafe test database cleanup target')
  c=admin.cursor();c.execute('DROP DATABASE '+quote(testname));c.close();admin.close()
if __name__=='__main__':
 try:
  name=run();write_json(HERE/'validation/isolated_validation_results.json',{'passed':True,'test_database_removed':True,'fixture_database':name,'migration_sha256':sha(MIG),'checks':len(RESULTS),'results':RESULTS});print('PASS:',len(RESULTS),'isolated checks; backup restore, migration, rollback and reapply passed; temporary database removed.')
 except Exception as e:
  write_json(HERE/'validation/isolated_validation_results.json',{'passed':False,'migration_sha256':sha(MIG),'checks':len(RESULTS),'results':RESULTS,'failure':str(e)});raise
