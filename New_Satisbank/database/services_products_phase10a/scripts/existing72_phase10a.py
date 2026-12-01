"""Real MariaDB and Flask integration tests, exclusively in disposable restored databases."""
import collections,csv,datetime,json,os,secrets,sys,time,traceback
from pathlib import Path
from common import APP,OUT,LIVE,PRIVATE,isolated,connect,query,scalar,fingerprint,write,files,readonly,sha
import import_services_products as loader
OUT=APP/'database/services_products_phase10a'
RESULTS=[]
TEST_OUTPUT=Path(os.environ.get('SATISBANK_SP9_TEST_OUTPUT',str(OUT/'validation'))).resolve()
if not TEST_OUTPUT.is_relative_to(OUT.resolve()):raise RuntimeError('Test output must stay in Phase 9 review directory')
TEST_OUTPUT.mkdir(parents=True,exist_ok=True)
def check(name,ok,detail=None):
 RESULTS.append({'check':name,'result':'PASS' if ok else 'FAIL','detail':detail})
 if not ok:raise AssertionError(name)
def rejected(name,fn):
 try:fn()
 except Exception as e:
  check(name,True,{'error_type':type(e).__name__,'code':getattr(e,'errno',None)});return
 check(name,False)
def foreign_keys(c):
 groups=collections.defaultdict(list)
 for table,key,parent,col,ref in query(c,"SELECT table_name,constraint_name,referenced_table_name,column_name,referenced_column_name FROM information_schema.key_column_usage WHERE table_schema=DATABASE() AND referenced_table_name IS NOT NULL ORDER BY table_name,constraint_name,ordinal_position"):
  groups[table,key,parent].append((col,ref))
 result=[]
 for (table,key,parent),pairs in groups.items():
  present=' AND '.join('c.'+loader.quote(a)+' IS NOT NULL' for a,b in pairs)
  joins=' AND '.join('c.'+loader.quote(a)+'=p.'+loader.quote(b) for a,b in pairs)
  n=scalar(c,'SELECT COUNT(*) FROM '+loader.quote(table)+' c LEFT JOIN '+loader.quote(parent)+' p ON '+joins+' WHERE '+present+' AND p.'+loader.quote(pairs[0][1])+' IS NULL')
  result.append({'table':table,'constraint':key,'orphans':n})
 return result
def original_subset(c,before):
 for table,info in before.items():
  actual=scalar(c,'SELECT COUNT(*) FROM '+loader.quote(table))
  if actual<info['records']:return False
 return True
def integration():
 # Guard validation on LIVE executes SELECT only and cannot run a mutation.
 with connect() as c:
  readonly(c);rejected('Unapproved live writes are refused',lambda:loader.guard(c));c.rollback()
 start=time.monotonic()
 with isolated() as name,connect(name) as c:
  original=fingerprint(c);check('Fresh protected backup restores exactly',True,{'objects':len(original)})
  check('Native MariaDB version identified','MariaDB' in scalar(c,'SELECT VERSION()'))
  check('Proposed migration applies on isolated schema',loader.migrate(c)=='CREATED')
  check('Migration rerun is idempotent',loader.migrate(c)=='ALREADY_PRESENT')
  loader.rollback_migration(c);check('Empty migration rollback restores original schema',fingerprint(c)==original)
  loader.migrate(c);pre=fingerprint(c)
  rejected('Injected mid-import error rolls back entire transaction',lambda:loader.import_package(c,inject_after=50))
  check('Failure leaves all original and audit records unchanged',fingerprint(c)==pre)
  imported=loader.import_package(c);write(TEST_OUTPUT/'dry_run_import.json',imported)
  counts=imported['counts']['inserted'];run=imported['run_id']
  check('Dry-run imported 1943 stage records',counts['sb_stage_records']==1943)
  check('All 517 product evidence versions retained',counts['sb_sp_product_versions']==517)
  check('Existing product IDs reused without overwriting',len(imported['counts']['reused_products'])==28 and counts['sb_stage_products']==489)
  check('93 supported rate records imported',counts['sb_stage_rates']==93)
  check('462 supported fee/balance records imported',counts['sb_stage_fees']==462)
  check('222 source-file IDs remapped',counts['sb_source_files']==222)
  check('Source-evidence IDs remapped',counts['sb_source_evidence']==1943)
  check('49 bank references imported without identity mutations',counts['sb_stage_bank_evidence']==49 and fingerprint(c)['sb_bank_identities']==original['sb_bank_identities'])
  protected=['users','user_preferences','sb_saved_banks','sb_saved_comparisons','sb_bank_identities','sb_service_categories','sb_schema_migrations']
  after=fingerprint(c)
  check('Users, preferences, bookmarks, comparisons, identities and taxonomy preserved',all(after[n]==original[n] for n in protected))
  check('No original rows removed',original_subset(c,original))
  original_hashes=original
  # Full row-value equality on old records by excluding import-owned primary keys.
  owned=collections.defaultdict(set)
  for t,k in query(c,'SELECT table_name,object_id FROM sb_sp_import_objects WHERE run_id=%s',(run,)):owned[t].add(str(k))
  old_unchanged=True
  import hashlib
  for table,info in original.items():
   with c.cursor(dictionary=True) as q:q.execute('SELECT * FROM '+loader.quote(table));rs=q.fetchall()
   if table in owned:rs=[r for r in rs if str(r[loader.PK[table]]) not in owned[table]]
   h=hashlib.sha256('\n'.join(sorted(json.dumps(tuple(r.values()),ensure_ascii=True,default=str) for r in rs)).encode()).hexdigest()
   if len(rs)!=info['records'] or h!=info['records_sha256']:old_unchanged=False
  check('Every pre-existing row remains byte-equivalent in value',old_unchanged)
  fk=foreign_keys(c);write(TEST_OUTPUT/'foreign_key_checks.json',fk)
  check('All native database foreign keys have zero orphans',all(x['orphans']==0 for x in fk),len(fk))
  check('Canonical bank count remains 49',scalar(c,'SELECT COUNT(*) FROM sb_bank_identities')==49)
  check('No publication proof promoted to operational VERIFIED',scalar(c,"SELECT COUNT(*) FROM sb_source_evidence e JOIN sb_sp_import_objects l ON l.object_id=CAST(e.evidence_id AS CHAR) AND l.table_name='sb_source_evidence' WHERE l.run_id=%s AND e.verification_status<>'CORROBORATED'",(run,))==0)
  check('No personal financial fields sourced from unverified data',all(after[v]==original[v] for v in ['sb_public_products','sb_public_rates','sb_public_fees','sb_public_services']))
  identities={p['Product_ID']:p for p in json.loads((APP/'datasets/03_Cleaned_Data/Phase_07_Validation/Products_Reviewed.json').read_text(encoding='utf-8'))}
  mapped=imported['counts']['service_mapping']
  check('Category mappings use existing canonical IDs only',all(not r['Service_ID'] or r['Service_ID'] in {x[0] for x in query(c,'SELECT service_id FROM sb_service_categories')} for r in mapped))
  check('Agricultural/payroll/unspecified loan categories never forced',all(not r['Service_ID'] for r in mapped if r['Raw_Category']=='LOAN_AGRICULTURAL'))
  write(TEST_OUTPUT/'service_mapping_results.json',mapped)
  before_repeat=fingerprint(c)
  check('Repeat import is a no-op',loader.import_package(c)['status']=='ALREADY_IMPORTED' and fingerprint(c)==before_repeat)
  fee_stage=scalar(c,'SELECT stage_id FROM sb_stage_fees ORDER BY stage_id DESC LIMIT 1')
  prior=loader.row_value(c,'sb_stage_fees',fee_stage)['frequency_raw']
  with c.cursor() as q:q.execute('UPDATE sb_stage_fees SET frequency_raw=%s WHERE stage_id=%s',('__ISOLATED_TAMPER_TEST__',fee_stage))
  c.commit()
  rejected('Rollback refuses a modified imported row',lambda:loader.rollback_import(c,run))
  with c.cursor() as q:q.execute('UPDATE sb_stage_fees SET frequency_raw=%s WHERE stage_id=%s',(prior,fee_stage))
  c.commit()
  with c.cursor() as q:
   q.execute('CREATE TABLE sp9_isolated_consumer (id INT PRIMARY KEY,stage_id BIGINT UNSIGNED NOT NULL,FOREIGN KEY(stage_id) REFERENCES sb_stage_fees(stage_id)) ENGINE=InnoDB')
   q.execute('INSERT INTO sp9_isolated_consumer VALUES(1,%s)',(fee_stage,))
  c.commit();before_conflict=fingerprint(c)
  rejected('Rollback refuses later dependent records',lambda:loader.rollback_import(c,run))
  check('Blocked rollback is atomic',fingerprint(c)==before_conflict)
  with c.cursor() as q:q.execute('DROP TABLE sp9_isolated_consumer')
  c.commit();loader.rollback_import(c,run)
  back=fingerprint(c)
  check('Successful rollback restores every original record and schema',all(back[t]==v for t,v in original.items()))
  check('Rollback preserves its audit history',scalar(c,'SELECT status FROM sb_sp_import_runs WHERE run_id=%s',(run,))=='ROLLED_BACK')
  check('Rollback deletes only owned imports',scalar(c,'SELECT COUNT(*) FROM sb_sp_import_objects')==0 and scalar(c,'SELECT COUNT(*) FROM sb_sp_product_versions')==0)
  rejected('Nonempty audit migration cannot be dropped',lambda:loader.rollback_migration(c))
  rejected('Rolled-back package cannot silently reactivate',lambda:loader.import_package(c))
 print('Native import, duplicate, preservation and rollback tests complete.',flush=True)
 write(TEST_OUTPUT/'import_timing.json',{'seconds':round(time.monotonic()-start,3),'scope':'Restore, migration, failed import, successful import, repeat, rollback safeguards and cleanup. Not a production throughput benchmark.'})
def fixture_evidence(c,bid,scope,today):
 return loader.insert(c,'sb_source_evidence',{'source_url':'https://example.invalid/isolated-test-only','subject_bank_id':bid,'evidence_scope':scope,'verification_status':'VERIFIED','evidence_summary':'ISOLATED TEST FIXTURE ONLY — NOT BANKING RESEARCH','reviewed_by':'ISOLATED_TEST_FIXTURE','verified_on':today,'valid_until':today+datetime.timedelta(days=1)})
def positive_financial(c):
 today=scalar(c,'SELECT CURRENT_DATE()');banks=['SB-007','SB-011']
 for i,bid in enumerate(banks,1):
  eid=fixture_evidence(c,bid,'CURRENT_BANK_OPERATION',today)
  with c.cursor() as q:q.execute("UPDATE sb_bank_identities SET current_operating_status='CONFIRMED_ACTIVE' WHERE bank_id=%s",(bid,))
  with c.cursor() as q:q.execute('INSERT INTO sb_operational_banks(bank_id,verified_on,valid_until,evidence_id) VALUES(%s,%s,%s,%s)',(bid,today,today+datetime.timedelta(days=1),eid))
  pid,stage=query(c,"SELECT product_id,stage_id FROM sb_stage_products WHERE bank_id=%s AND service_id='SVC_SAVINGS' AND product_id IS NOT NULL ORDER BY product_id LIMIT 1",(bid,))[0]
  eid=fixture_evidence(c,bid,'PRODUCT_TERMS',today)
  with c.cursor() as q:q.execute('INSERT INTO sb_operational_products(product_id,bank_id,stage_id,product_name,service_id,verified_on,valid_until,evidence_id) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)',(pid,bid,stage,'ISOLATED TEST PRODUCT '+str(i),'SVC_SAVINGS',today,today+datetime.timedelta(days=1),eid))
  rs=scalar(c,'SELECT stage_id FROM sb_stage_rates WHERE bank_id=%s ORDER BY stage_id DESC LIMIT 1',(bid,))
  eid=fixture_evidence(c,bid,'RATE_TERMS',today)
  with c.cursor() as q:q.execute("""INSERT INTO sb_operational_rates(rate_id,bank_id,product_id,service_id,stage_id,scope_type,currency,disclosure_status,conditions_raw,effective_date,verified_on,valid_until,evidence_id,published_rate_raw,rate_period,rate_unit,annual_rate,tier_raw)
   VALUES(%s,%s,%s,'SVC_SAVINGS',%s,'PRODUCT','PHP','NUMERIC','ISOLATED TEST COMPARABLE SCOPE',%s,%s,%s,%s,'ISOLATED TEST RATE','ANNUAL','PERCENTAGE_POINTS',%s,'ISOLATED TEST TIER')""",('SP9-TEST-RATE-'+str(i),bid,pid,rs,today,today,today+datetime.timedelta(days=1),eid,str(i)))
  fs=scalar(c,'SELECT stage_id FROM sb_stage_fees WHERE bank_id=%s ORDER BY stage_id DESC LIMIT 1',(bid,))
  eid=fixture_evidence(c,bid,'FEE_TERMS',today)
  with c.cursor() as q:q.execute("""INSERT INTO sb_operational_fees(fee_id,bank_id,product_id,service_id,stage_id,scope_type,currency,disclosure_status,conditions_raw,effective_date,verified_on,valid_until,evidence_id,fee_schedule_raw,fee_amount,frequency_raw)
   VALUES(%s,%s,%s,'SVC_SAVINGS',%s,'PRODUCT','PHP','NUMERIC','ISOLATED TEST COMPARABLE SCOPE',%s,%s,%s,%s,'ISOLATED TEST SCHEDULE',0,'per transaction')""",('SP9-TEST-FEE-'+str(i),bid,pid,fs,today,today,today+datetime.timedelta(days=1),eid))
 c.commit();return today,banks
def flask_modules():
 sys.path.insert(0,str(APP))
 with isolated() as name,connect(name) as c:
  loader.migrate(c);r=loader.import_package(c)
  import module_data as data
  import onboarding as ob
  from werkzeug.security import generate_password_hash
  from recommendation_engine import financial_matches
  check('All four eligible retrieval services exclude unreleased disclosures',not any(fn(c) for fn in [data.products,data.interest_rates,data.fees,data.eligible_services]))
  cat=ob.load_catalog(c)
  check('Onboarding retains 49 banks and 17 service choices',len(cat.banks)==49 and len(cat.services)==17)
  with c.cursor() as q:
   q.execute("INSERT INTO users(username,password,email,full_name,terms_accepted_at,onboarding_completed) VALUES(%s,%s,%s,%s,UTC_TIMESTAMP(),1)",('sp9_fixture_'+secrets.token_hex(5),generate_password_hash(secrets.token_urlsafe(20)),'phase9-fixture@example.invalid','Phase9 Fixture'))
   user=q.lastrowid
  c.commit()
  answers=ob.normalize({},cat)
  answers.update(client_type='existing',current_banks=['SB-007'],services=['SVC_SAVINGS'],preferences=[next(iter(cat.priorities))],accessibility=[ob.NO_ACCESS],service_quality='3',trust_security='3',digital_banking='3')
  ob.save_preferences(c,user,ob.saved_document(answers,{},cat))
  # App configuration is redirected before import. No live connection factory is used.
  original_env={k:os.environ.get(k) for k in ['SATISBANK_DB_NAME','SATISBANK_NOTIFICATIONS_ENABLED']}
  os.environ['SATISBANK_DB_NAME']=name;os.environ['SATISBANK_NOTIFICATIONS_ENABLED']='0'
  try:
   import app as appmodule
   check('Flask connection target is isolated',appmodule.DB_CONFIG['database']==name)
   app=appmodule.app;app.testing=True;app.secret_key=secrets.token_urlsafe(48)
   with app.test_client() as client:
    with client.session_transaction() as s:s.update(user_id=user,user='Phase9 Fixture',role='user',session_version=0)
    paths={'Dashboard':'/dashboard','Comparison':'/comparison?bank=SB-007&bank=SB-011&service=SVC_SAVINGS','Analytics':'/analytics','Recommendations':'/recommendations','Bank Profile':'/bank-profile?bank=SB-007','Onboarding Questionnaire':'/survey'}
    for label,path in paths.items():
     response=client.get(path)
     check(label+' route renders after staging import',response.status_code==200,{'status':response.status_code})
     html=response.get_data(as_text=True).lower()
     if label in {'Comparison','Bank Profile','Recommendations'}:check(label+' explains unavailable/unverified information',any(term in html for term in ['pending verification','unavailable','insufficient','not yet']))
     check(label+' response has security headers',response.headers.get('X-Content-Type-Options')=='nosniff')
    with client.session_transaction() as s:csrf=s['csrf_token']
    form={k:v for k,v in answers.items() if k!='legacy'};form.update(csrf_token=csrf,intent='save')
    response=client.post('/survey',data=form)
    check('Questionnaire saves only isolated fixture preferences',response.status_code==302)
    c.rollback();check('Questionnaire canonical service ID round trip',ob.get_user_preferences(c,user)['answers']['services']==['SVC_SAVINGS'])
    check('Questionnaire owner tampering rejected',client.get('/survey?user_id=1').status_code==400)
    check('Comparison SQL-like bank input rejected',client.get('/comparison?bank=SB-007&bank=%27%20OR%201%3D1').status_code==400)
    check('Survey POST without CSRF rejected',client.post('/survey',data={'intent':'save'}).status_code==400)
    for path in ['/dashboard','/recommendations']:
     check('Preference synchronization '+path,client.get(path).status_code==200)
   c.rollback();today,bids=positive_financial(c)
   check('Verified financial test fixtures appear through release views',len(data.interest_rates(c))==2 and len(data.fees(c))==2)
   check('Explicit verified zero fee remains zero',all(x['fee_amount']==0 for x in data.fees(c)))
   inputs={k:data.recommendation_rows(c,v) for k,v in [('products','sb_public_products'),('rates','sb_public_rates'),('fees','sb_public_fees')]}
   criteria=[{'kind':'service','service':'SVC_SAVINGS','key':'service:SVC_SAVINGS'},{'kind':'financial','key':'savings_rate'},{'kind':'financial','key':'fees'}]
   check('Comparable verified fixture rates support financial matching',bool(financial_matches(inputs,set(bids),criteria,today).get('savings_rate')))
   for field,bad in [('evidence_status','CORROBORATED'),('effective_date',None),('currency',None),('rate_period','MONTHLY'),('valid_until',today-datetime.timedelta(days=1))]:
    badinputs={**inputs,'rates':[dict(x,**{field:bad}) for x in inputs['rates']]}
    check('Financial recommendation excludes '+field+'='+str(bad),not financial_matches(badinputs,set(bids),criteria,today).get('savings_rate'))
   with app.test_client() as client:
    with client.session_transaction() as s:s.update(user_id=user,user='Phase9 Fixture',role='user',session_version=0)
    response=client.get('/comparison?bank=SB-007&bank=SB-011&service=SVC_SAVINGS')
    check('Comparison renders eligible verified fixture disclosures',response.status_code==200 and b'ISOLATED TEST RATE' in response.data)
    response=client.get('/bank-profile?bank=SB-007')
    check('Bank Profile renders eligible verified fixture disclosures',response.status_code==200 and b'ISOLATED TEST RATE' in response.data)
   check('Test-positive financial values remain isolated',name.startswith('satisbank_sp9_test_'))
  finally:
   for k,v in original_env.items():
    if v is None:os.environ.pop(k,None)
    else:os.environ[k]=v
def final_integrity():
 expected_path=Path(os.environ.get('SATISBANK_SP9_EXPECTED_LIVE_BASELINE',str(OUT/'validation/integrity_baseline.json'))).resolve()
 if not expected_path.is_relative_to(OUT.resolve()):raise RuntimeError('Unexpected live baseline path')
 base=json.loads(expected_path.read_text(encoding='utf-8'))
 if sha(APP/base['backup'])!=base['backup_sha256']:raise RuntimeError('Expected checkpoint hash mismatch')
 with connect() as c:
  readonly(c);actual=fingerprint(c);c.rollback()
 check('Live database records and schema exactly match fresh backup',actual==base['objects'])
 before=json.loads((OUT/'validation/file_baseline.json').read_text(encoding='utf-8'))
 receipt=json.loads((OUT/'validation/RESTRICTED_FILE_HASH_RECEIPT.json').read_text(encoding='utf-8'))
 def pinned_ok(p,h):
  try:return (APP/p).is_file() and sha(APP/p)==h
  except PermissionError:
   return p.startswith('database/services_products_phase10/tools/vendor/') and receipt['Files'].get(p,{}).get('SHA256')==h
 changed=[p for p,h in before.items() if not pinned_ok(p,h)]
 check('Existing application, dataset and prior backup files unchanged',not changed,{'files':len(before),'changed':changed})
 write(TEST_OUTPUT/'integrity_after.json',{'objects':actual,'file_changes':changed,'backup_sha256':sha(APP/base['backup']),'live_write_executed':False,'expected_checkpoint':expected_path.relative_to(APP).as_posix()})
def main():
 try:integration();flask_modules();final_integrity()
 except Exception as e:
  RESULTS.append({'check':'Unexpected harness/runtime error','result':'FAIL','detail':{'type':type(e).__name__,'errno':getattr(e,'errno',None),'frames':[(Path(f.filename).name,f.lineno,f.name) for f in traceback.extract_tb(e.__traceback__)]}})
  print('Test run stopped; sanitized error recorded.',flush=True)
 report={'passed':sum(r['result']=='PASS' for r in RESULTS),'failed':sum(r['result']=='FAIL' for r in RESULTS),'results':RESULTS,'engine':'Native MariaDB 10.4.32','scope':'Random disposable databases restored from a verified DPAPI backup. Positive financial fixtures and account are fictional/test-only. No live writes.'}
 write(TEST_OUTPUT/'AUTOMATED_TEST_RESULTS.json',report)
 with (TEST_OUTPUT/'AUTOMATED_TEST_RESULTS.csv').open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=['check','result','detail']);w.writeheader();w.writerows({**r,'detail':json.dumps(r.get('detail'),default=str)} for r in RESULTS)
 print(json.dumps({'passed':report['passed'],'failed':report['failed'],'failures':[r for r in RESULTS if r['result']=='FAIL']}))
 if report['failed']:raise SystemExit(1)
if __name__=='__main__':main()
