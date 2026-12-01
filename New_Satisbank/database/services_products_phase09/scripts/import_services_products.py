"""Manifest-pinned Phase 9 staging importer. All tests write only to random isolated databases."""
import collections,csv,datetime,hashlib,json,re
from pathlib import Path
from common import APP,OUT,PACKAGE,LIVE,TEST_PREFIX,quote,sha,query,scalar,write,readonly,connect,backup_paths
PK={'sb_source_files':'source_file_id','sb_dataset_registry':'dataset_id','sb_import_batches':'batch_id','sb_source_evidence':'evidence_id',
'sb_stage_records':'stage_id','sb_stage_bank_evidence':'stage_id','sb_stage_products':'stage_id','sb_stage_rates':'stage_id',
'sb_stage_fees':'stage_id','sb_stage_service_evidence':'stage_id','sb_sp_product_versions':'stage_id'}
MIGRATION=OUT/'migrations/001_import_audit_and_product_versions.proposed.sql'
NEW_TABLES=['sb_sp_import_runs','sb_sp_import_objects','sb_sp_product_versions']
EXACT_CATEGORIES={'DEPOSIT_SAVINGS':'SVC_SAVINGS','DEPOSIT_CHECKING':'SVC_CHECKING','DEPOSIT_TIME':'SVC_TIME_DEPOSIT','CARD_CREDIT':'SVC_CREDIT_CARD','CARD_DEBIT':'SVC_DEBIT_CARD','SERVICE_DIGITAL':'SVC_DIGITAL_BANKING','SERVICE_REMITTANCE':'SVC_REMITTANCE','LOAN_HOUSING':'SVC_HOUSING_LOAN','LOAN_BUSINESS':'SVC_BUSINESS_LOAN','LOAN_MICROFINANCE':'SVC_MICROFINANCE'}
def category(product):
 cat=product['Service_Category'];name=product['Official_Product_Name']
 if cat=='DEPOSIT_BASIC' and re.search(r'\bsavings\b',name,re.I):return 'SVC_SAVINGS'
 if cat=='LOAN_VEHICLE' and re.search(r'\b(auto|automobile|car)\b',name,re.I):return 'SVC_AUTO_LOAN'
 if cat in {'LOAN_OTHER','LOAN_PAYROLL_PENSION'} and re.search(r'\bpersonal loan\b',name,re.I):return 'SVC_PERSONAL_LOAN'
 return EXACT_CATEGORIES.get(cat)
def rows(p):
 with Path(p).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f,strict=True))
def jsonhash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,default=str,ensure_ascii=True).encode()).hexdigest()
def guard(c,approval=None):
 name=scalar(c,'SELECT DATABASE()')
 if re.fullmatch(TEST_PREFIX+r'[0-9a-f]{32}',name):return
 if name!=LIVE:raise RuntimeError('Unapproved target database')
 if not approval:raise PermissionError('Live database writes require explicit user approval artifact')
 a=json.loads(Path(approval).read_text(encoding='utf-8'));base,backup=backup_paths()
 if a.get('baseline_file'):
  base=(APP/a['baseline_file']).resolve()
  if not base.is_relative_to((OUT/'validation').resolve()):raise PermissionError('Unsafe approval baseline path')
  backup=APP/json.loads(base.read_text(encoding='utf-8'))['backup']
 if (a.get('decision')!='APPROVED_BY_USER' or a.get('database')!=LIVE or
     a.get('package_sha256')!=sha(PACKAGE/'CSV_MANIFEST.json') or
     a.get('migration_sha256')!=sha(MIGRATION) or a.get('backup_sha256')!=sha(backup) or
     a.get('importer_sha256')!=sha(Path(__file__)) or a.get('helper_sha256')!=sha(Path(__file__).with_name('common.py')) or
     a.get('baseline_sha256')!=sha(base) or not a.get('user_approval_reference')):raise PermissionError('Live approval does not match reviewed artifacts')
 if datetime.datetime.now().timestamp()-backup.stat().st_mtime>86400:raise PermissionError('A fresh protected backup is required before live writes')
 baseline=json.loads(base.read_text(encoding='utf-8'))
 current=set(n for (n,) in query(c,'SHOW TABLES'))
 if current-set(baseline['objects'])-set(NEW_TABLES):raise PermissionError('New live objects require a fresh baseline')
 owned=collections.defaultdict(set)
 if 'sb_sp_import_objects' in current:
  for table,key in query(c,'SELECT table_name,object_id FROM sb_sp_import_objects'):
   if table not in PK:raise PermissionError('Unexpected owned object table')
   owned[table].add(str(key))
 from common import ddl
 for table,prior in baseline['objects'].items():
  if table not in current:raise PermissionError('A baseline object is missing')
  definition=re.sub(r' AUTO_INCREMENT=\d+','',ddl(c,table))
  if hashlib.sha256(definition.encode()).hexdigest()!=prior['schema_sha256']:raise PermissionError('Original schema changed since backup')
  with c.cursor(dictionary=True) as q:
   q.execute('SELECT * FROM '+quote(table));existing=q.fetchall()
  if table in owned:existing=[r for r in existing if str(r[PK[table]]) not in owned[table]]
  encoded=sorted(json.dumps(tuple(r.values()),ensure_ascii=True,default=str) for r in existing)
  if len(encoded)!=prior['records'] or hashlib.sha256('\n'.join(encoded).encode()).hexdigest()!=prior['records_sha256']:
   raise PermissionError('Original live records changed; preserve additions with a fresh baseline')
def statements(text):
 text=re.sub(r'^\s*--.*$','',text,flags=re.M)
 return [s.strip() for s in text.split(';') if s.strip()]
def migrate(c,approval=None):
 guard(c,approval)
 present=set(n for (n,) in query(c,'SHOW TABLES'))
 if any(n in present for n in NEW_TABLES):
  if not all(n in present for n in NEW_TABLES):raise RuntimeError('Partial migration needs review')
  expected={'sb_sp_import_runs':['run_id','package_sha256','payload_sha256','status','started_at','finished_at','counts_json'],
   'sb_sp_import_objects':['run_id','table_name','object_id','ordinal_no','record_sha256'],
   'sb_sp_product_versions':['stage_id','entity_type','run_id','product_id','bank_id','service_id','official_product_name','source_key','publication_status']}
  if any([r[0] for r in query(c,'SHOW COLUMNS FROM '+quote(n))]!=cols for n,cols in expected.items()):raise RuntimeError('Migration shape mismatch')
  return 'ALREADY_PRESENT'
 with c.cursor() as q:
  for sql in statements(MIGRATION.read_text(encoding='utf-8')):q.execute(sql)
 c.commit();return 'CREATED'
def rollback_migration(c,approval=None):
 guard(c,approval)
 if any(scalar(c,'SELECT COUNT(*) FROM '+quote(n)) for n in NEW_TABLES):raise RuntimeError('Migration rollback refuses nonempty audit/history tables')
 with c.cursor() as q:
  for n in reversed(NEW_TABLES):q.execute('DROP TABLE '+quote(n))
 c.commit()
def package():
 csv.field_size_limit(32*1024*1024)
 manifest=json.loads((PACKAGE/'CSV_MANIFEST.json').read_text(encoding='utf-8'))
 for f in manifest['Files']:
  p=APP/f['Path']
  if not p.resolve().is_relative_to((APP/'datasets/07_Final_Dataset').resolve()):raise RuntimeError('Unsafe package path')
  if sha(p)!=f['SHA256'] or len(rows(p))!=f['Rows']:raise RuntimeError('Package checksum/row drift')
 payload=json.loads((PACKAGE/'PAYLOAD_MANIFEST.json').read_text(encoding='utf-8'))
 if sha(APP/payload['Schema'])!=payload['Schema_SHA256']:raise RuntimeError('Prior schema reference changed')
 for s in payload['Archive_Sources']:
  if sha(APP/s['source_file'])!=s['source_sha256']:raise RuntimeError('Source archive changed')
 data={t:rows(PACKAGE/(t+'.csv')) for t in manifest['Load_Order']}
 approved={r['Record_ID'] for r in rows(APP/'datasets/07_Final_Dataset/approved_data/Published_Claims.csv')}
 products={r['Product_ID']:r for r in json.loads((APP/'datasets/03_Cleaned_Data/Phase_07_Validation/Products_Reviewed.json').read_text(encoding='utf-8')) if r['Phase7_Identity_Result']=='SUPPORTED_PUBLISHED_IDENTITY'}
 held={r['Claim_ID'] for r in json.loads((APP/'datasets/05_Validation_Reports/Phase_08_Final_Integration/SEMANTIC_HOLDS.json').read_text(encoding='utf-8'))}
 claim_rows=[r for r in data['sb_stage_records'] if r['entity_type'] in {'RATE','FEE','OTHER'}]
 if len(claim_rows)!=1183 or {r['record_key'] for r in claim_rows}!=approved or approved&held:raise RuntimeError('Approved-claim gate failed')
 if any(json.loads(r['raw_payload'])['Phase7_Status']!='VERIFIED' for r in claim_rows):raise RuntimeError('Unverified/historical payload attempted')
 return manifest,data,products
def insert(c,table,values):
 if table not in PK and table not in NEW_TABLES:raise ValueError('Unapproved import table')
 with c.cursor() as q:
  cols=list(values);q.execute('INSERT INTO '+quote(table)+' ('+','.join(quote(k) for k in cols)+') VALUES ('+','.join(['%s']*len(cols))+')',tuple(values[k] for k in cols))
  return q.lastrowid
def row_value(c,table,key):
 with c.cursor(dictionary=True) as q:
  q.execute('SELECT * FROM '+quote(table)+' WHERE '+quote(PK[table])+'=%s',(key,));return q.fetchone()
def import_package(c,approval=None,inject_after=None):
 guard(c,approval);manifest,data,products=package();package_sha=sha(PACKAGE/'CSV_MANIFEST.json');payload_sha=sha(PACKAGE/'stage_payload.csv')
 c.rollback()
 if scalar(c,"SELECT GET_LOCK('satisbank_sp9_import',10)")!=1:raise RuntimeError('Another import is running')
 owned=[];maps=collections.defaultdict(dict);counts=collections.Counter();reused_products=[];mapping=[]
 def own(table,key):
  owned.append((table,key));counts[table]+=1;return key
 def new(table,v):
  key=insert(c,table,v);return own(table,v[PK[table]] if PK[table] in v else key)
 try:
  c.rollback();c.start_transaction()
  prior=query(c,'SELECT run_id,status,counts_json FROM sb_sp_import_runs WHERE package_sha256=%s FOR UPDATE',(package_sha,))
  if prior:
   if prior[0][1]!='IMPORTED':raise RuntimeError('A rolled-back/incomplete run needs an explicit new review')
   run=prior[0][0]
   ledger=query(c,'SELECT table_name,object_id,record_sha256 FROM sb_sp_import_objects WHERE run_id=%s',(run,))
   if not ledger or any(jsonhash(row_value(c,t,key))!=h for t,key,h in ledger):raise RuntimeError('Previously imported records drifted')
   c.rollback();return {'status':'ALREADY_IMPORTED','run_id':run,'counts':json.loads(prior[0][2])}
  run=insert(c,'sb_sp_import_runs',{'package_sha256':package_sha,'payload_sha256':payload_sha,'status':'RUNNING','started_at':datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)})
  def clean(r):return {k:None if v=='' else v for k,v in r.items()}
  for original in data['sb_source_files']:
   r=clean(original);local=r.pop('source_file_id')
   found=query(c,'SELECT source_file_id FROM sb_source_files WHERE source_file=%s AND source_sha256=%s',(r['source_file'],r['source_sha256']))
   maps['source'][local]=found[0][0] if found else new('sb_source_files',r)
  for original in data['sb_dataset_registry']:
   r=clean(original);found=query(c,'SELECT source_sha256,manifest_sha256 FROM sb_dataset_registry WHERE dataset_id=%s',(r['dataset_id'],))
   if found:
    if found[0]!=(r['source_sha256'],r['manifest_sha256']):raise RuntimeError('Dataset registry conflict')
   else:new('sb_dataset_registry',r)
  for original in data['sb_import_batches']:
   r=clean(original);local=r.pop('batch_id')
   if query(c,'SELECT batch_id FROM sb_import_batches WHERE idempotency_key=%s',(r['idempotency_key'],)):raise RuntimeError('Batch was previously imported outside this run ledger')
   r.update(batch_status='RUNNING',started_at=datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None))
   maps['batch'][local]=new('sb_import_batches',r)
  for original in data['sb_source_evidence']:
   r=clean(original);local=r.pop('evidence_id');r['source_file_id']=maps['source'][str(r['source_file_id'])]
   # CORROBORATED publication must never be upgraded through import.
   if r['verification_status']!='CORROBORATED' or any(r.get(k) for k in ['reviewed_by','verified_on','valid_until']):raise RuntimeError('Unsupported operational evidence promotion')
   maps['evidence'][local]=new('sb_source_evidence',r)
  for pos,original in enumerate(data['sb_stage_records'],1):
   r=clean(original);local=r.pop('stage_id');r['batch_id']=maps['batch'][str(r['batch_id'])]
   r['source_file_id']=maps['source'][str(r['source_file_id'])];r['source_evidence_id']=maps['evidence'][str(r['source_evidence_id'])]
   maps['stage'][local]=new('sb_stage_records',r)
   if inject_after is not None and pos==inject_after:raise RuntimeError('INJECTED_FAILURE_FOR_ISOLATED_ROLLBACK_TEST')
  for original in data['sb_stage_bank_evidence']:
   r=clean(original);r['stage_id']=maps['stage'][str(r['stage_id'])];new('sb_stage_bank_evidence',r)
  taxonomy={r[0] for r in query(c,'SELECT service_id FROM sb_service_categories')}
  for original in data['sb_stage_products']:
   r=clean(original);local=r['stage_id'];r['stage_id']=maps['stage'][str(local)]
   p=products[r['product_id']];sid=category(p)
   if sid and sid not in taxonomy:raise RuntimeError('Missing approved service taxonomy identity')
   found=query(c,'SELECT bank_id,product_name,stage_id FROM sb_stage_products WHERE product_id=%s',(r['product_id'],))
   if found:
    if found[0][0]!=r['bank_id']:raise RuntimeError('Canonical product belongs to another bank')
    reused_products.append({'Product_ID':r['product_id'],'Existing_Name':found[0][1],'Published_Name':r['product_name'],'Existing_Stage_ID':found[0][2]})
   else:
    r['service_id']=sid;new('sb_stage_products',r)
   new('sb_sp_product_versions',{'stage_id':r['stage_id'],'entity_type':'PRODUCT','run_id':run,'product_id':r['product_id'],'bank_id':r['bank_id'],'service_id':sid,'official_product_name':r['product_name'],'source_key':p['Identity_Reason'].split(' | ')[-1],'publication_status':'CORROBORATED'})
   mapping.append({'Product_ID':r['product_id'],'Bank_ID':r['bank_id'],'Raw_Category':p['Service_Category'],'Service_ID':sid,'Status':'MAPPED_SUBSET_TO_EXISTING_CATEGORY' if sid else 'UNRESOLVED_NO_FORCED_CATEGORY'})
  for table in ['sb_stage_rates','sb_stage_fees','sb_stage_service_evidence']:
   for original in data[table]:
    r=clean(original);r['stage_id']=maps['stage'][str(r['stage_id'])]
    pid=r.get('product_id')
    if pid:r['service_id']=category(products[pid])
    elif table=='sb_stage_service_evidence':r['service_id']=EXACT_CATEGORIES.get(r['raw_service_category'])
    new(table,r)
  for batch in maps['batch'].values():
   with c.cursor() as q:q.execute("UPDATE sb_import_batches SET batch_status='SUCCEEDED',records_accepted=%s,finished_at=UTC_TIMESTAMP() WHERE batch_id=%s",(len(data['sb_stage_records']),batch))
  for ordinal,(table,key) in enumerate(owned,1):
   insert(c,'sb_sp_import_objects',{'run_id':run,'table_name':table,'object_id':str(key),'ordinal_no':ordinal,'record_sha256':jsonhash(row_value(c,table,key))})
  result={'inserted':dict(counts),'stage_rows':len(data['sb_stage_records']),'product_versions':len(mapping),'reused_products':reused_products,'service_mapping':mapping}
  with c.cursor() as q:q.execute("UPDATE sb_sp_import_runs SET status='IMPORTED',finished_at=UTC_TIMESTAMP(),counts_json=%s WHERE run_id=%s",(json.dumps(result),run))
  c.commit();return {'status':'IMPORTED','run_id':run,'counts':result}
 except Exception:c.rollback();raise
 finally:query(c,"SELECT RELEASE_LOCK('satisbank_sp9_import')")
def rollback_import(c,run_id,approval=None):
 guard(c,approval);c.rollback()
 if scalar(c,"SELECT GET_LOCK('satisbank_sp9_import',10)")!=1:raise RuntimeError('Another import is running')
 try:
  c.rollback();c.start_transaction()
  run=query(c,'SELECT status FROM sb_sp_import_runs WHERE run_id=%s FOR UPDATE',(run_id,))
  if not run or run[0][0]!='IMPORTED':raise RuntimeError('Run is not an imported run')
  ledger=query(c,'SELECT table_name,object_id,record_sha256 FROM sb_sp_import_objects WHERE run_id=%s ORDER BY ordinal_no DESC',(run_id,))
  if any(t not in PK or jsonhash(row_value(c,t,k))!=h for t,k,h in ledger):raise RuntimeError('Imported records changed; rollback needs review')
  with c.cursor() as q:
   for table,key,_ in ledger:q.execute('DELETE FROM '+quote(table)+' WHERE '+quote(PK[table])+'=%s',(key,))
   q.execute('DELETE FROM sb_sp_import_objects WHERE run_id=%s',(run_id,))
   q.execute("UPDATE sb_sp_import_runs SET status='ROLLED_BACK',finished_at=UTC_TIMESTAMP() WHERE run_id=%s",(run_id,))
  c.commit()
 except Exception:c.rollback();raise
 finally:query(c,"SELECT RELEASE_LOCK('satisbank_sp9_import')")
if __name__=='__main__':
 import argparse
 parser=argparse.ArgumentParser();parser.add_argument('command',choices=['migrate','import','rollback','rollback-migration']);parser.add_argument('--database',required=True);parser.add_argument('--live-approval');parser.add_argument('--run-id',type=int)
 args=parser.parse_args()
 try:
  with connect(args.database) as c:
   if args.command=='migrate':result=migrate(c,args.live_approval)
   elif args.command=='import':result=import_package(c,args.live_approval)
   elif args.command=='rollback':result=rollback_import(c,args.run_id,args.live_approval)
   else:result=rollback_migration(c,args.live_approval)
  print(json.dumps(result,default=str))
 except Exception as e:
  print(json.dumps({'status':'REFUSED_OR_ROLLED_BACK','error_type':type(e).__name__,'code':getattr(e,'errno',None),'details':'No sensitive source rows or credentials emitted.'}));raise SystemExit(1)
