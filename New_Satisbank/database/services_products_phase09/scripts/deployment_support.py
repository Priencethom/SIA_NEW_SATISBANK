"""Controlled deployment mechanics. No application/configuration files are edited."""
import collections,contextlib,datetime,hashlib,json,os,re,secrets,subprocess,sys,time,zlib
from pathlib import Path
from uuid import uuid4
import psutil
from common import APP,OUT,PRIVATE,LIVE,TEST_PREFIX,connect,query,scalar,fingerprint,ddl,quote,sha,write,crypt,capture
import import_services_products as loader
DEP=OUT/'deployment'
LOCK='satisbank_sp9_import'
APP_WRITES={'users','user_preferences','sb_saved_banks','sb_saved_comparisons'}
def load(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def stamp():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def checked_pins():
 pins=load(OUT/'LIVE_APPROVAL_TEMPLATE.json')
 paths={'package_sha256':APP/'datasets/07_Final_Dataset/database_ready/CSV_MANIFEST.json',
 'migration_sha256':loader.MIGRATION,'importer_sha256':OUT/'scripts/import_services_products.py','helper_sha256':OUT/'scripts/common.py'}
 result={k:sha(p) for k,p in paths.items()}
 if any(result[k]!=pins[k] for k in result):raise RuntimeError('A reviewed migration/importer/helper/package pin differs')
 # Check every final dataset file, including all CSVs, against the Phase 8 inventory.
 import csv
 with (APP/'datasets/07_Final_Dataset/FILE_INVENTORY.csv').open(encoding='utf-8',newline='') as f:entries=list(csv.DictReader(f))
 for r in entries:
  p=(APP/'datasets/07_Final_Dataset'/r['Relative Path']).resolve()
  if not p.is_relative_to((APP/'datasets/07_Final_Dataset').resolve()) or sha(p)!=r['SHA256']:raise RuntimeError('Phase 8 artifact checksum differs')
 loader.package()
 return {**result,'phase8_files_checked':len(entries)}
def fresh_checkpoint(role):
 # Preserve the previously reviewed public inventory byte-for-byte; backup SQL remains encrypted.
 prior=OUT/'validation/live_schema_inventory.json';prior_bytes=prior.read_bytes() if prior.exists() else None
 known=set((OUT/'validation').glob('pre_deployment_*.json'))
 try:capture(refresh=True)
 finally:
  if prior_bytes is not None:prior.write_bytes(prior_bytes)
 new=set((OUT/'validation').glob('pre_deployment_*.json'))-known
 if len(new)!=1:raise RuntimeError('Fresh checkpoint was not uniquely identified')
 p=new.pop();base=load(p)
 if sha(APP/base['backup'])!=base['backup_sha256']:raise RuntimeError('Fresh protected backup checksum mismatch')
 archive=json.loads(zlib.decompress(crypt((APP/base['backup']).read_bytes(),True)))
 if archive['fingerprint']!=base['objects']:raise RuntimeError('Fresh backup fingerprints differ')
 write(DEP/(role+'_checkpoint_reference.json'),{'role':role,'baseline_file':p.relative_to(APP).as_posix(),'baseline_sha256':sha(p),'backup':base['backup'],'backup_sha256':base['backup_sha256'],'captured_utc':base['captured_utc']})
 return p
@contextlib.contextmanager
def restored_checkpoint(path):
 base=load(path);backup=APP/base['backup']
 if sha(backup)!=base['backup_sha256']:raise RuntimeError('Checkpoint checksum changed')
 archive=json.loads(zlib.decompress(crypt(backup.read_bytes(),True)))
 name=TEST_PREFIX+uuid4().hex
 with connect(False) as server,server.cursor() as admin:
  admin.execute('CREATE DATABASE '+quote(name)+' CHARACTER SET utf8mb4 COLLATE utf8mb4_bin')
  try:
   with connect(name) as c,c.cursor() as q:
    for sql in archive['sql']:q.execute(sql)
    c.commit()
    if fingerprint(c)!=base['objects']:raise RuntimeError('Selected deployment checkpoint restore differs')
   yield name
  finally:
   if not re.fullmatch(TEST_PREFIX+r'[0-9a-f]{32}',name):raise RuntimeError('Unsafe isolated cleanup target')
   admin.execute('DROP DATABASE '+quote(name))
def dictrows(c,sql,args=()):
 with c.cursor(dictionary=True) as q:q.execute(sql,args);return q.fetchall()
def schema_snapshot(c):
 result={}
 for name in loader.NEW_TABLES:
  definition=re.sub(r' AUTO_INCREMENT=\d+','',ddl(c,name))
  columns=dictrows(c,"SELECT ORDINAL_POSITION,COLUMN_NAME,COLUMN_TYPE,IS_NULLABLE,COLUMN_DEFAULT,EXTRA,COLUMN_KEY,CHARACTER_SET_NAME,COLLATION_NAME,GENERATION_EXPRESSION FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name=%s ORDER BY ordinal_position",(name,))
  constraints=dictrows(c,"SELECT constraint_name,constraint_type FROM information_schema.table_constraints WHERE table_schema=DATABASE() AND table_name=%s ORDER BY constraint_name",(name,))
  checks=dictrows(c,"SELECT constraint_name,check_clause FROM information_schema.check_constraints WHERE constraint_schema=DATABASE() AND table_name=%s ORDER BY constraint_name",(name,))
  fk=dictrows(c,"SELECT constraint_name,ordinal_position,column_name,referenced_table_name,referenced_column_name FROM information_schema.key_column_usage WHERE table_schema=DATABASE() AND table_name=%s AND referenced_table_name IS NOT NULL ORDER BY constraint_name,ordinal_position",(name,))
  rules=dictrows(c,"SELECT constraint_name,match_option,update_rule,delete_rule,referenced_table_name FROM information_schema.referential_constraints WHERE constraint_schema=DATABASE() AND table_name=%s ORDER BY constraint_name",(name,))
  idx=dictrows(c,'SHOW INDEX FROM '+quote(name))
  idx=[{k:v for k,v in r.items() if k not in {'Table','Cardinality'}} for r in idx]
  idx.sort(key=lambda r:(r['Key_name'],r['Seq_in_index']))
  engine=query(c,"SELECT engine,table_collation,row_format FROM information_schema.tables WHERE table_schema=DATABASE() AND table_name=%s",(name,))
  result[name]={'definition':definition,'columns':columns,'constraints':constraints,'checks':checks,'foreign_keys':fk,'reference_rules':rules,'indexes':idx,'storage':engine}
 return json.loads(json.dumps(result,default=str))
def require_schema(c,expected):
 actual=schema_snapshot(c)
 if actual!=expected:raise RuntimeError('Complete native schema, constraint, index or FK differs')
 return actual
def acquire(c):
 c.rollback()
 if scalar(c,'SELECT GET_LOCK(%s,10)',(LOCK,))!=1:raise RuntimeError('Import lock could not be acquired')
 if scalar(c,'SELECT IS_USED_LOCK(%s)',(LOCK,))!=scalar(c,'SELECT CONNECTION_ID()'):raise RuntimeError('Import lock owner mismatch')
def release(c):
 c.rollback();query(c,'SELECT RELEASE_LOCK(%s)',(LOCK,))
@contextlib.contextmanager
def application_read_barrier(target):
 # A distinct session keeps table READ locks while writer transactions/DDL commit.
 guard=connect(target)
 protected=sorted(n for n,k in query(guard,'SHOW FULL TABLES') if k=='BASE TABLE' and n not in loader.PK and n not in loader.NEW_TABLES)
 if not APP_WRITES<=set(protected):guard.close();raise RuntimeError('An application-owned writable table lacks protection')
 try:
  with guard.cursor() as q:
   q.execute('SET SESSION lock_wait_timeout=10')
   q.execute('LOCK TABLES '+','.join(quote(n)+' READ' for n in protected))
  yield {'protected_tables':protected,'guard_connection_id':scalar(guard,'SELECT CONNECTION_ID()')}
 finally:
  try:
   with guard.cursor() as q:q.execute('UNLOCK TABLES')
  finally:guard.close()
@contextlib.contextmanager
def paused_application_processes():
 suspended=[]
 try:
  for p in psutil.process_iter(['pid','name','cwd']):
   try:
    if p.pid==os.getpid() or not p.info['cwd'] or Path(p.info['cwd']).resolve()!=APP.resolve():continue
    if not any(s in p.info['name'].lower() for s in ['python','flask']):continue
    argv=p.cmdline()
    if any('app.py' in x or 'flask' in x or 'serve_' in x for x in argv):
     created=p.create_time();p.suspend();suspended.append((p.pid,created))
   except psutil.NoSuchProcess:continue
   except psutil.AccessDenied:raise RuntimeError('Application process could not be safely paused')
  yield [pid for pid,created in suspended]
 finally:
  for pid,created in reversed(suspended):
   try:
    p=psutil.Process(pid)
    if p.create_time()==created:p.resume()
   except psutil.NoSuchProcess:pass
def all_foreign_keys(c):
 groups=collections.defaultdict(list)
 for table,name,parent,col,ref in query(c,"SELECT table_name,constraint_name,referenced_table_name,column_name,referenced_column_name FROM information_schema.key_column_usage WHERE table_schema=DATABASE() AND referenced_table_name IS NOT NULL ORDER BY table_name,constraint_name,ordinal_position"):
  groups[table,name,parent].append((col,ref))
 result=[]
 for (table,name,parent),pairs in groups.items():
  joins=' AND '.join('c.'+quote(a)+'=p.'+quote(b) for a,b in pairs)
  present=' AND '.join('c.'+quote(a)+' IS NOT NULL' for a,b in pairs)
  count=scalar(c,'SELECT COUNT(*) FROM '+quote(table)+' c LEFT JOIN '+quote(parent)+' p ON '+joins+' WHERE '+present+' AND p.'+quote(pairs[0][1])+' IS NULL')
  result.append({'table':table,'constraint':name,'parent':parent,'orphan_rows':count})
 if any(r['orphan_rows'] for r in result):raise RuntimeError('A foreign key orphan exists')
 return result
def verify_delta(c,baseline,expected_schema,run):
 require_schema(c,expected_schema)
 actual=fingerprint(c)
 if set(actual)!=set(baseline['objects'])|set(loader.NEW_TABLES):raise RuntimeError('Unexpected live object inventory')
 ledger=query(c,'SELECT table_name,object_id,record_sha256 FROM sb_sp_import_objects WHERE run_id=%s',(run,))
 owned=collections.defaultdict(set)
 for table,key,h in ledger:
  if table not in loader.PK or loader.jsonhash(loader.row_value(c,table,key))!=h:raise RuntimeError('Owned import row hash differs')
  owned[table].add(str(key))
 for table,prior in baseline['objects'].items():
  if actual[table]['schema_sha256']!=prior['schema_sha256']:raise RuntimeError('An original schema changed')
  rows=dictrows(c,'SELECT * FROM '+quote(table))
  if table in owned:rows=[r for r in rows if str(r[loader.PK[table]]) not in owned[table]]
  encoded=sorted(json.dumps(tuple(r.values()),ensure_ascii=True,default=str) for r in rows)
  if len(encoded)!=prior['records'] or hashlib.sha256('\n'.join(encoded).encode()).hexdigest()!=prior['records_sha256']:raise RuntimeError('An original record changed or disappeared')
 expected={'sb_source_files':222,'sb_dataset_registry':1,'sb_import_batches':1,'sb_source_evidence':1943,'sb_stage_records':1943,'sb_stage_bank_evidence':49,'sb_stage_products':489,'sb_stage_rates':93,'sb_stage_fees':462,'sb_stage_service_evidence':194,'sb_sp_product_versions':517}
 if {k:len(v) for k,v in owned.items()}!=expected:raise RuntimeError('Imported row counts differ from the approved plan')
 counts={n:v['records'] for n,v in actual.items()}
 for table,delta in expected.items():
  if counts[table]!=baseline['objects'].get(table,{}).get('records',0)+delta:raise RuntimeError('Unexpected table count delta')
 if counts['sb_sp_import_runs']!=1 or counts['sb_sp_import_objects']!=sum(expected.values()):raise RuntimeError('Unexpected audit counts')
 rejected={r['Claim_ID'] for r in load(APP/'datasets/05_Validation_Reports/Phase_08_Final_Integration/SEMANTIC_HOLDS.json')}
 current=dictrows(c,"SELECT s.record_key,s.raw_payload,s.entity_type FROM sb_stage_records s JOIN sb_sp_import_objects o ON o.table_name='sb_stage_records' AND o.object_id=CAST(s.stage_id AS CHAR) WHERE o.run_id=%s",(run,))
 if len(current)!=1943 or any(r['record_key'] in rejected for r in current):raise RuntimeError('A rejected claim entered approved staging')
 financial=[r for r in current if r['entity_type'] in {'RATE','FEE'}]
 if len(financial)!=555 or any(json.loads(r['raw_payload']).get('Phase7_Status')!='VERIFIED' or json.loads(r['raw_payload']).get('Duplicate_Of') for r in financial):raise RuntimeError('Unverified/duplicate financial claim entered staging')
 if scalar(c,"SELECT COUNT(*) FROM sb_sp_product_versions WHERE run_id=%s AND service_id IS NULL",(run,))!=61:raise RuntimeError('Unresolved mapping count differs')
 ev=scalar(c,"SELECT COUNT(*) FROM sb_source_evidence e JOIN sb_sp_import_objects o ON o.table_name='sb_source_evidence' AND o.object_id=CAST(e.evidence_id AS CHAR) WHERE o.run_id=%s AND (e.verification_status<>'CORROBORATED' OR e.reviewed_by IS NOT NULL OR e.verified_on IS NOT NULL OR e.valid_until IS NOT NULL)",(run,))
 if ev:raise RuntimeError('Publication evidence was promoted or assigned invented verification metadata')
 return {'objects':actual,'counts':counts,'owned_rows':len(ledger),'foreign_keys':all_foreign_keys(c),'schema_complete_match':True,'original_records_preserved':True,'rejected_claims_excluded':True,'unresolved_mapping_count':61,'operational_release_changed':False}
def run_existing_tests(output,expected_checkpoint=None):
 env=dict(os.environ);env['SATISBANK_SP9_TEST_OUTPUT']=str(output)
 if expected_checkpoint:env['SATISBANK_SP9_EXPECTED_LIVE_BASELINE']=str(expected_checkpoint)
 else:env.pop('SATISBANK_SP9_EXPECTED_LIVE_BASELINE',None)
 output.mkdir(parents=True,exist_ok=True)
 p=subprocess.run([sys.executable,'-B',str(OUT/'scripts/test_integration.py')],cwd=APP,env=env,capture_output=True)
 # Test tool stdout is sanitized by the harness; private HTML/account values are not logged.
 (output/'runner_output.txt').write_bytes(p.stdout+p.stderr)
 result=load(output/'AUTOMATED_TEST_RESULTS.json')
 if p.returncode or result['failed'] or result['passed']!=72:raise RuntimeError('The 72-check integration suite did not pass')
 return result
