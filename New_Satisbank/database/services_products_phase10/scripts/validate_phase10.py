"""Phase 10 audit checks and real MariaDB candidate tests. No live writes."""
import collections,csv,datetime,hashlib,json,math,os,sys,traceback,zipfile
from pathlib import Path
from openpyxl import load_workbook
from evidence_audit import *
sys.path.insert(0,str(APP/'database/services_products_phase09/scripts'))
from common import connect,readonly,fingerprint,isolated,query,scalar,sha
import import_services_products as loader
import existing72_phase10 as fixture
RESULTS=[]
def check(name,ok,detail=None):
 RESULTS.append({'check':name,'result':'PASS' if ok else 'FAIL','detail':detail})
 if not ok:raise AssertionError(name)
def clean(n):return read(OUT/'cleaned'/(n+'.json'))
def rejected(name,c,fn):
 try:fn()
 except Exception as e:
  c.rollback();check(name,True,{'type':type(e).__name__,'code':getattr(e,'errno',None)});return
 c.rollback();check(name,False)
def audit():
 expected={'products':605,'publication_versions':517,'interest_rates':455,'fees_balances':558,'services':1615,'banks':251,'source_evidence':1956}
 tables=dict(zip(expected,['sb_stage_products','sb_sp_product_versions','sb_stage_rates','sb_stage_fees','sb_stage_service_evidence','sb_stage_bank_evidence','sb_source_evidence']))
 for n,total in expected.items():
  rs=clean(n);native=TABLE[tables[n]]
  check('All requested '+n+' records audited',len(rs)==len(native)==total)
  pk='Source Registry Evidence ID' if n=='source_evidence' else 'stage_id'
  check(n+' audit primary keys unique and retained',len({r[pk] for r in rs})==total and {r[pk] for r in rs}=={r['evidence_id' if n=='source_evidence' else 'stage_id'] for r in native})
  check(n+' legacy/import provenance explicit',all(r.get('Legacy Or New') in {'LEGACY_RETAINED','PHASE9_IMPORT'} for r in rs) if n!='publication_versions' else all(r['run_id']==1 for r in rs))
  if n!='source_evidence':
   check(n+' staging foreign keys retained',all(r['stage_id'] in STAGE for r in rs))
   check(n+' bank/category references valid',all((r.get('bank_id') is None or r['bank_id'] in BANKS) and (not r.get('service_id') or r['service_id'] in TAX) for r in rs))
 for name in ['sb_sp_product_versions','sb_stage_rates','sb_stage_fees']:
  check(name+' same-bank product ownership',all(not r.get('product_id') or (r['product_id'] in LIVE_PRODUCTS and LIVE_PRODUCTS[r['product_id']]['bank_id']==r['bank_id']) for r in TABLE[name]))
 check('Source evidence foreign keys valid',all(not r['source_file_id'] or r['source_file_id'] in FILES for r in EVIDENCE.values()))
 check('All staging evidence pointers valid',all(not r.get('source_evidence_id') or r['source_evidence_id'] in EVIDENCE for r in STAGE.values()))
 check('536 product IDs and 69 category-only references kept distinct',len(LIVE_PRODUCTS)==536 and sum(not r['product_id'] for r in TABLE['sb_stage_products'])==69)
 check('517 publication identities reference real same-bank products',len(VERSIONS)==517 and all(v['bank_id']==LIVE_PRODUCTS[pid]['bank_id'] for pid,v in VERSIONS.items()))
 check('Original 17 categories and all 49 bank IDs preserved',len(TAX)==17 and len(BANKS)==49)
 mappings=clean('mapping_review')
 check('All 61 mapping cases reconciled',len(mappings)==61 and len({r['Product ID'] for r in mappings})==61 and all(not VERSIONS[r['Product ID']]['service_id'] for r in mappings))
 check('40 proposed existing categories and 21 unknowns',sum(bool(r['Proposed Category ID']) for r in mappings)==40 and sum(not r['Proposed Category ID'] for r in mappings)==21 and all(not r['Proposed Category ID'] or r['Proposed Category ID'] in TAX for r in mappings))
 imported={str(r['record_key']):DATA[r['stage_id']] for r in TABLE['sb_stage_records'] if owned('sb_stage_records',r['stage_id'])}
 held=read(APP/'datasets/05_Validation_Reports/Phase_08_Final_Integration/SEMANTIC_HOLDS.json')
 check('All seven semantic fee holds remain excluded from approved staging',len(held)==7 and not {r['Claim_ID'] for r in held}.intersection(imported))
 check('Duplicate claim occurrences not reimported',all(not d.get('Duplicate_Of') for d in imported.values()))
 check('Historical claims not promoted into current-publication batch',all(d.get('Phase7_Temporal_Status')!='HISTORICAL' and d.get('Phase7_Status')!='HISTORICAL' for d in imported.values()))
 check('1943 import-owned records retain their original ownership ledger',len(imported)==1943)
 check('No classification-based agricultural mapping imposed',all(not r['Proposed Category ID'] for r in mappings if r['Product ID'] in {'PRD-0155','PRD-0156','PRD-0158','PRD-0159','PRD-0160','PRD-0178','PRD-0209','PRD-0210','PRD-0246'}))
 check('All four conflicts matched to current BSP subtype code 2',len(clean('classification_review'))==4 and {r['Bank ID'] for r in clean('classification_review')}=={'SB-002','SB-004','SB-016','SB-027'} and all(r['Current BSP Classification Code']=='2' and r['Current BSP Classification Label']=='Universal Banks (UBs)' and not r['Live Classification Changed'] for r in clean('classification_review')))
 check('No invented exact AUB upgrade day',next(r for r in clean('classification_review') if r['Bank ID']=='SB-002')['Historical Upgrade Date Reported'] is None)
 check('All 49 regulator identity matches investigated',len(clean('bank_identity_review'))==49 and all(r['Current Identity Matched'] for r in clean('bank_identity_review')))
 for kind,n in [('RATE','interest_rates'),('FEE','fees_balances')]:
  rs=clean(n);original={r['rate_id' if kind=='RATE' else 'fee_id']:r for r in TABLE[tables[n]]}
  check(kind+' original values and financial units unaltered',all(all(r[k]==v for k,v in original[r['Record ID']].items()) for r in rs))
  check(kind+' zero preserved and not inferred from missing',all(r[k]==v for r in rs for k,v in original[r['Record ID']].items() if k in {'annual_rate','monthly_rate','minimum_rate','maximum_rate','fee_amount','initial_deposit','maintaining_balance','balance_to_earn_interest'}))
  check(kind+' access never substituted as effective date',all(r['Source Access Used As Effective'] is False for r in rs))
  check(kind+' valid effective dates require bounded current evidence',all(not r['Verified Effective Date'] or (r['Scoped Current Value Supported'] and r['Effective Date Semantics Verified'] and r['Verified Effective Date']==r['Stored Effective Date']) for r in rs))
  check(kind+' no automatic current financial verification',all(r['Current Financial Validity Established'] is False and r['Operationally Eligible'] is False for r in rs))
 check('Only five explicitly effective scoped rates pass fact preparation',sum(r['Phase10 Status']=='Ready for Review' for r in clean('interest_rates'))==5 and all(r['bank_id']=='SB-047' and r['product_id']=='PRD-0036' and r['Verified Effective Date']=='2026-08-24' for r in clean('interest_rates') if r['Phase10 Status']=='Ready for Review'))
 check('No fee effective dates inferred',not any(r['Effective Date Semantics Verified'] for r in clean('fees_balances')))
 check('CBS employer documents excluded from borrower-document support',next(r for r in clean('products') if r['product_id']=='PRD-0512')['Application Documents Supported'] is False)
 check('Menu/contact-only product mentions not ready',all(r['Phase10 Status']!='Ready for Review' for r in clean('products') if r['product_id'] in {'PRD-0026','PRD-0266'}))
 check('Legacy source metadata never upgraded automatically',all(r['Operational Review Metadata Complete'] is False for r in clean('source_evidence')) and collections.Counter(e['verification_status'] for e in EVIDENCE.values())=={'UNVERIFIED':10,'CORROBORATED':1946})
 sources=read(OUT/'evidence/SOURCE_FETCH_RESULTS.json')
 check('314 source requests unique and access-dated',len(sources)==314 and len({r['URL'] for r in sources})==314 and all(r['Access_UTC'] for r in sources))
 archive_errors=[]
 for h in sources:
  for pathkey,hashkey in [('Archive_File','Archive_SHA256'),('Text_File','Text_SHA256')]:
   if h.get(pathkey) and (not (APP/h[pathkey]).is_file() or (h.get(hashkey) and sha(APP/h[pathkey])!=h[hashkey])):archive_errors.append(h['Evidence_ID'])
 check('All retained current raw/text evidence hashes valid',not archive_errors,archive_errors)
 check('HTTP 200 never marked certified current offer',all(r.get('Current_Offer_Certified') is False for r in sources))
 check('13 inherited source hash/evidence gaps explicitly retained',sum(not r['Source File SHA256 Valid'] for r in clean('source_evidence'))==13)
 # Scope regression: distinct rail/fee type conditions cannot be merged solely by bank, NULL product or amount.
 ds=clean('duplicate_review')
 check('No false same-amount fee/rail conflicts generated',not ds)
 from build_record_audits import duplicates_and_conflicts
 check('Duplicate/conflict scope includes attribute and field',"'Field'" in (OUT/'scripts/build_record_audits.py').read_text(encoding='utf-8') and duplicates_and_conflicts()==ds)
 check('Unresolved legacy financial conflicts remain explicit',sum(r['Phase10 Status']=='Conflicting Information' for r in clean('interest_rates'))==58)
def gates():
 candidates=clean('candidates')
 check('3331 candidates have stable unique IDs',len(candidates)==len({r['Candidate ID'] for r in candidates})==3331)
 check('Candidate labels are within the eight approved states',all(r['Candidate Status'] in ALLOWED for r in candidates))
 check('All actual reviewer/approval/validity fields remain NULL',all(all(r.get(k) is None for k in ['Reviewer Identity','Reviewer Approval','Verified On','Valid Until']) for r in candidates))
 check('No actual candidate passes release or recommendation gate',all(not assert_operational_gate(r) and r['Operational Insert Eligible'] is False and r['Personalized Recommendation Eligible'] is False for r in candidates))
 check('59 reviewable facts are not release approvals',sum(r['Candidate Status']=='Ready for Review' for r in candidates)==59)
 check('Geographic limits disclosed rather than invented',all('confirmed Pangasinan product availability not established' in r['Geographic Applicability'] for r in candidates))
 # Explicit fictional fixtures below are never written to candidate files or live storage.
 base={'Candidate Status':'Ready for Review','Entity Type':'RATE','Evidence Status':'VERIFIED','Reviewer Identity':'ISOLATED_TEST_ONLY','Reviewer Approval':True,
 'Verified On':str(ASOF),'Valid Until':str(ASOF+datetime.timedelta(days=1)),'Current Operating Bank Proof':True,'Parent Dependencies Approved':True,'Source Scope Approved':True,
 'Bank ID':'SB-047','Product ID':'PRD-0036','Proposed Category ID':'SVC_TIME_DEPOSIT','Verified Effective Date':str(ASOF),'Expiration Date':None,
 'Scoped Current Value Supported':True,'Currency':'PHP','Financial Terms Complete For Human Review':True,'Conditions':'FICTIONAL TEST SCOPE','Rate Period':'ANNUAL','Rate Unit':'PERCENTAGE_POINTS','Rate Type':'FICTIONAL TEST REGULAR','Balance Tier Or Tenor':'FICTIONAL TEST TIER','Numeric Value':0}
 # Select a real registry category for structural-only fixtures.
 base['Proposed Category ID']=next(iter(TAX))
 check('Fully explicit fictional zero-rate fixture passes preparation gate',assert_operational_gate(base))
 for field,bad in [('Candidate Status','Historical'),('Candidate Status','Expired'),('Candidate Status','Rejected'),('Candidate Status','Conflicting Information'),('Candidate Status','Not Publicly Disclosed'),
 ('Candidate Status','Not Applicable'),('Candidate Status','Requires Additional Evidence'),('Evidence Status','CORROBORATED'),('Reviewer Identity',None),('Reviewer Approval','True'),
 ('Current Operating Bank Proof','True'),('Parent Dependencies Approved',False),('Source Scope Approved',False),('Bank ID','SB-NONEXISTENT'),('Product ID','PRD-0001'),('Proposed Category ID','SVC-UNKNOWN'),
 ('Verified On',str(ASOF+datetime.timedelta(days=1))),('Valid Until',str(ASOF-datetime.timedelta(days=1))),('Verified Effective Date',None),('Verified Effective Date',str(ASOF+datetime.timedelta(days=1))),
 ('Expiration Date','bad-date'),('Expiration Date',str(ASOF-datetime.timedelta(days=1))),('Scoped Current Value Supported',False),('Currency',None),('Rate Period','UNKNOWN'),('Rate Unit','UNKNOWN'),
 ('Numeric Value',None),('Numeric Value',float('nan')),('Financial Terms Complete For Human Review',False),('Missing Operational Requirements','Unapproved parent'),
 ('Category Mapping Requires Approval',True),('Name Reconciliation Required',True)]:
  check('Release gate rejects '+field+'='+str(bad),not assert_operational_gate({**base,field:bad}))
 check('Historical/expired/conflict status rules exercised',node_status(['HISTORICAL'])=='Historical' and node_status(['CONFLICTING'])=='Conflicting Information' and node_status([],True)=='Expired')
def workbooks():
 inventory=read(OUT/'validation/WORKBOOK_INVENTORY.json')
 for item in inventory:
  p=OUT/item['File']
  with zipfile.ZipFile(p) as z:check(item['File']+' ZIP/XML container readable',z.testzip() is None)
  w=load_workbook(p,data_only=False,read_only=False)
  check(item['File']+' sheets/counts match inventory',{s.title:s.max_row-1 for s in w}==item['Sheets'])
  check(item['File']+' filters/freeze panes applied',all(s.freeze_panes=='A2' and s.auto_filter.ref for s in w))
  check(item['File']+' values are not executable formulas',all(c.data_type!='f' for s in w for row in s for c in row))
  if item['File']=='UPDATED_COMPLETENESS_REPORT.xlsx':
   s=w['D012-D018 Fixed Profiles'];ix=[c.value for c in s[1]].index('Phase10 Field Completeness')+1
   check('Completeness fractional metrics use percent formatting',s.cell(2,ix).number_format=='0.00%')
  w.close()
 with (OUT/'OPERATIONAL_RELEASE_CANDIDATES.csv').open(encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
 cs=clean('candidates')
 check('UTF-8 candidate CSV has all 3331 unique IDs',len(rows)==3331 and {r['Candidate ID'] for r in rows}=={r['Candidate ID'] for r in cs})
 check('CSV NULL reviewer values stay empty',all(all(r[k]=='' for k in ['Reviewer Identity','Reviewer Approval','Verified On','Valid Until']) for r in rows))
 check('CSV preserves explicit boolean false, not truthy approval',all(r['Operational Insert Eligible']=='False' and r['Personalized Recommendation Eligible']=='False' for r in rows))
 w=load_workbook(OUT/'OPERATIONAL_RELEASE_CANDIDATES.xlsx',read_only=True,data_only=True)
 iterator=w['Release Candidates'].values;headers=next(iterator);excel={dict(zip(headers,row))['Candidate ID']:dict(zip(headers,row)) for row in iterator}
 check('Excel and JSON candidate statuses reconcile',all(excel[r['Candidate ID']]['Candidate Status']==r['Candidate Status'] for r in cs))
 w.close()
def native():
 # All write helpers are reachable only after common.isolated() supplies a random disposable name.
 with isolated() as name,connect(name) as c:
  check('Native candidate writes target a disposable schema',name.startswith('satisbank_sp9_test_'))
  loader.migrate(c);loader.import_package(c)
  before=fingerprint(c)
  today,bids=fixture.positive_financial(c)
  check('Operational positive fixtures have scoped FK-linked parents',scalar(c,'SELECT COUNT(*) FROM sb_public_rates')==2 and scalar(c,'SELECT COUNT(*) FROM sb_public_fees')==2)
  # Fixture inserts commit intentionally. Actual research data is not reclassified.
  baseline=fingerprint(c)
  def sql(statement,args=()):
   with c.cursor() as q:q.execute(statement,args)
  cases=[
  ('Native duplicate product primary key rejected',"INSERT INTO sb_operational_products SELECT * FROM sb_operational_products LIMIT 1",()),
  ('Native wrong-bank product ownership rejected',"UPDATE sb_operational_products SET bank_id='SB-011' WHERE bank_id='SB-007'",()),
  ('Native unknown category rejected',"UPDATE sb_operational_products SET service_id='SVC_NONEXISTENT'",()),
  ('Native inverted validity dates rejected',"UPDATE sb_operational_rates SET valid_until=DATE_SUB(verified_on,INTERVAL 1 DAY)",()),
  ('Native annual numeric value with monthly basis rejected',"UPDATE sb_operational_rates SET rate_period='MONTHLY'",()),
  ('Native negative fee rejected',"UPDATE sb_operational_fees SET fee_amount=-1",()),
  ('Native undisclosed numeric fee rejected',"UPDATE sb_operational_fees SET disclosure_status='UNDISCLOSED'",()),
  ('Native unverified financial evidence rejected',"UPDATE sb_operational_rates SET evidence_status='CORROBORATED'",())]
  for title,statement,args in cases:
   rejected(title,c,lambda statement=statement,args=args:sql(statement,args))
   check(title+' leaves database unchanged',fingerprint(c)==baseline)
  sql("UPDATE sb_operational_fees SET fee_amount=12 WHERE bank_id='SB-007'")
  c.rollback();check('Explicit rollback restores successful uncommitted changes',fingerprint(c)==baseline)
  sql("SAVEPOINT phase10_candidate")
  sql("UPDATE sb_operational_rates SET annual_rate=0 WHERE bank_id='SB-007'")
  sql("ROLLBACK TO SAVEPOINT phase10_candidate")
  c.rollback();check('Candidate savepoint rollback retains exact fixture state',fingerprint(c)==baseline)
  fk=fixture.foreign_keys(c);write(OUT/'validation/CANDIDATE_NATIVE_FOREIGN_KEYS.json',fk)
  check('All native candidate FKs have zero orphans',all(r['orphans']==0 for r in fk),len(fk))
  sys.path.insert(0,str(APP))
  import module_data as data
  from recommendation_engine import financial_matches
  inputs={k:data.recommendation_rows(c,v) for k,v in [('products','sb_public_products'),('rates','sb_public_rates'),('fees','sb_public_fees')]}
  criteria=[{'kind':'service','service':'SVC_SAVINGS','key':'service:SVC_SAVINGS'},{'kind':'financial','key':'savings_rate'},{'kind':'financial','key':'fees'}]
  check('Real engine accepts two comparable isolated verified fixture banks',bool(financial_matches(inputs,set(bids),criteria,today).get('savings_rate')))
  for field,bad in [('evidence_status','CORROBORATED'),('effective_date',None),('expiration_date',today-datetime.timedelta(days=1)),('rate_period','MONTHLY'),('currency',None),('valid_until',today-datetime.timedelta(days=1))]:
   badinputs={**inputs,'rates':[dict(x,**{field:bad}) for x in inputs['rates']]}
   check('Real recommendation engine excludes '+field+'='+str(bad),not financial_matches(badinputs,set(bids),criteria,today).get('savings_rate'))
  check('One-bank financial evidence cannot yield comparative financial scores',not financial_matches(inputs,{bids[0]},criteria,today).get('savings_rate'))
  sql("UPDATE sb_source_evidence SET verified_on=DATE_SUB(CURDATE(),INTERVAL 2 DAY),valid_until=DATE_SUB(CURDATE(),INTERVAL 1 DAY) WHERE source_url='https://example.invalid/isolated-test-only' AND evidence_scope='RATE_TERMS'")
  check('Expired source evidence hidden by actual public views',scalar(c,'SELECT COUNT(*) FROM sb_public_rates')==0)
  c.rollback()
  check('Zero monetary fees preserved by actual retrieval',all(r['fee_amount']==0 for r in data.fees(c)))
  # Unwind every fictional operational graph and evidence row inside the disposable schema.
  for table in ['sb_operational_fees','sb_operational_rates','sb_operational_products','sb_operational_banks']:sql('DELETE FROM '+table)
  sql("DELETE FROM sb_source_evidence WHERE source_url='https://example.invalid/isolated-test-only'")
  for bid in bids:sql('UPDATE sb_bank_identities SET current_operating_status=%s WHERE bank_id=%s',(BANKS[bid]['current_operating_status'],bid))
  c.commit();check('Isolated candidate graph rollback restores pre-fixture records exactly',fingerprint(c)==before)
def final_integrity():
 baseline=read(OUT/'validation/integrity_baseline.json')
 with connect() as c:
  readonly(c);actual=fingerprint(c)
  keys=fixture.foreign_keys(c);c.rollback()
 check('Live schema/records/views match accepted Phase9 and Phase10 baseline',actual==baseline['objects'])
 check('Every live FK retains zero orphan relationships',all(r['orphans']==0 for r in keys),len(keys))
 write(OUT/'validation/FINAL_LIVE_FOREIGN_KEYS.json',keys)
 changes=[f for f,h in baseline['files'].items() if not (APP/f).is_file() or sha(APP/f)!=h]
 check('All 4972 pinned application/dataset/Phase9/backup files unchanged',len(baseline['files'])==4972 and not changes,changes)
 check('Phase9 protected recovery checkpoint hash unchanged',sha(APP/baseline['backup'])==baseline['backup_sha256'])
 expected={'users':8,'user_preferences':2,'sb_saved_banks':2,'sb_saved_comparisons':1,'sb_bank_identities':49,'sb_service_categories':17}
 check('All protected account/application row counts preserved',all(actual[t]['records']==n for t,n in expected.items()))
 write(OUT/'validation/FINAL_INTEGRITY.json',{'objects':actual,'files_pinned':len(baseline['files']),'file_changes':changes,'live_writes':False,'all_foreign_keys_checked':len(keys),'backup_sha256':sha(APP/baseline['backup'])})
def main():
 try:audit();gates();workbooks();native();final_integrity()
 except Exception as e:
  RESULTS.append({'check':'Unexpected validation exception','result':'FAIL','detail':{'type':type(e).__name__,'frames':[(Path(f.filename).name,f.lineno,f.name) for f in traceback.extract_tb(e.__traceback__)]}})
 report={'passed':sum(r['result']=='PASS' for r in RESULTS),'failed':sum(r['result']=='FAIL' for r in RESULTS),'results':RESULTS,
 'scope':'Complete frozen staging audit, Excel/CSV validation, candidate-only policy, real MariaDB disposable positive/negative fixtures, existing recommendation engine, SELECT-only live integrity.'}
 write(OUT/'validation/PHASE10_AUTOMATED_TEST_RESULTS.json',report)
 with (OUT/'validation/PHASE10_AUTOMATED_TEST_RESULTS.csv').open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=['check','result','detail']);w.writeheader();w.writerows({**r,'detail':json.dumps(r['detail'],default=str)} for r in RESULTS)
 print(json.dumps({'passed':report['passed'],'failed':report['failed'],'failures':[r for r in RESULTS if r['result']=='FAIL']}),flush=True)
 if report['failed']:raise SystemExit(1)
if __name__=='__main__':main()
