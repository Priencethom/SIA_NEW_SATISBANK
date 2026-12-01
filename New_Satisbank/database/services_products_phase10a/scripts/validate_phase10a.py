"""Phase 10A acceptance validation and complete-graph native rehearsal, isolated only."""
import collections,csv,datetime,hashlib,json,sys,traceback,zipfile
from pathlib import Path
from openpyxl import load_workbook
from build_dataset import APP,OUT,P10,read,write,old,SOURCES,ASOF,PRIORITY
sys.path.insert(0,str(APP/'database/services_products_phase09/scripts'))
from common import connect,readonly,fingerprint,isolated,query,scalar,sha
import import_services_products as loader
sys.path.insert(0,str(P10/'scripts'))
import existing72_phase10 as helpers
RESULTS=[]
def check(name,ok,detail=None):
 RESULTS.append({'check':name,'result':'PASS' if ok else 'FAIL','detail':detail})
 if not ok:raise AssertionError(name)
def data(n):return read(OUT/'cleaned'/(n+'.json'))
def sql(c,s,args=()):
 with c.cursor() as q:q.execute(s,args)
def rejects(name,c,fn):
 try:fn()
 except Exception as e:
  c.rollback();check(name,True,{'error_type':type(e).__name__,'code':getattr(e,'errno',None)});return
 c.rollback();check(name,False)
def artifacts():
 b=data('bank_verification');p=data('products');r=data('rates');f=data('fees');s=data('services');c=data('candidates');br={x['Bank ID']:x for x in b};pr={x['Product ID']:x for x in p}
 check('All49 original bank IDs retained with exact canonical names',len(b)==49 and {x['Bank ID'] for x in b}==set(old.BANKS) and all(x['Canonical Bank Name']==old.BANKS[x['Bank ID']]['official_name'] for x in b))
 check('All18 explicit priorities selected',{x['Bank ID'] for x in b if x['Priority']}==PRIORITY)
 check('17 priority and34 total operating packages supported',sum(x['Priority'] and x['Operating Evidence Supported'] for x in b)==17 and sum(x['Operating Evidence Supported'] for x in b)==34)
 check('GM Bank is not promoted by stale news or registration alone',br['SB-018']['Operating Evidence Supported'] is False and br['SB-018']['Review Status']=='Requires Additional Evidence')
 check('Current bank evidence uses actual dated sources within90days',all(x['Operating Evidence As Of'] and 0<=(ASOF-datetime.date.fromisoformat(x['Operating Evidence As Of'])).days<=90 and x['Operating Evidence Summary'] and x['Operating Source URL'] in SOURCES for x in b if x['Operating Evidence Supported']))
 check('PDIC name matches have recorded row/page evidence and dated scope',all(x['PDIC Listed Evidence'] and x['PDIC Directory As Of']=='2026-04-15' and all(e['Page'] and e['Matched Name'] and e['Evidence Summary'] for e in x['PDIC Evidence']) for x in b))
 check('No local branch activity inferred from national or PDIC listings',all('active local branch' in x['Geographic Scope'] for x in b))
 check('All61 category cases retained;32high8medium21unresolved',len(data('mapping_review'))==61 and collections.Counter(x['Mapping Confidence'] for x in data('mapping_review'))=={'High':32,'Medium':8,'Insufficient':21})
 check('All40 proposals remain within existing17 categories',sum(bool(x['Proposed Category ID']) for x in data('mapping_review'))==40 and all(not x['Proposed Category ID'] or x['Proposed Category ID'] in old.TAX for x in data('mapping_review')))
 check('Four exact regulator corrections preserved as proposals',len(data('classification_corrections'))==4 and all(x['Current BSP Classification Code']=='2' and x['Live Classification Changed'] is False for x in data('classification_corrections')))
 oldready={x['Product ID'] for x in read(P10/'cleaned/candidates.json') if x['Entity Type']=='PRODUCT' and x['Candidate Status']=='Ready for Review'}
 check('All54 correct prior product packages preserved',oldready.issubset(pr) and all(pr[pid]['Source Terms Supported'] for pid in oldready))
 check('59 selected native product IDs have same-bank ownership',len(p)==59 and all(x['Product ID'] in old.LIVE_PRODUCTS and old.LIVE_PRODUCTS[x['Product ID']]['bank_id']==x['Bank ID'] for x in p))
 check('56 products have review-ready required source terms',sum(x['Source Terms Supported'] for x in p)==56 and all(x['Eligibility Requirements'] and x['Application Requirements'] and x['Product Description'] for x in p if x['Source Terms Supported']))
 check('New Tonik account and TD requirements fully scoped',all(pr[pid]['Source Terms Supported'] and pr[pid]['Additional Evidence URLs'] for pid in ['PRD-0036','PRD-0704']))
 check('Maybank incomplete documents and EW TD eligibility remain explicit holds',all(pr[pid]['Review Status']=='Requires Additional Evidence' for pid in ['PRD-0563','PRD-0565','PRD-0327']))
 check('54 conditional product graphs have supported bank parents',sum(x['Conditional Operational Eligibility'] for x in p)==54 and all(br[x['Bank ID']]['Operating Evidence Supported'] and x['Source Terms Supported'] for x in p if x['Conditional Operational Eligibility']))
 check('Rates31 and fees75 stable unique identities',len(r)==31 and len(f)==75 and len({x['Record ID'] for x in r+f})==106)
 check('Six review-ready rate packages retain real native staging FKs',sum(x['Financial Release Fields Supported'] for x in r)==6 and all(x['Source Stage ID'] in old.STAGE and x['Supported Effective Date'] and x['Rate Period']=='ANNUAL' for x in r if x['Financial Release Fields Supported']))
 check('Five Tonik dated terms preserve original values and explicit bonus exclusion',sum(x['Bank ID']=='SB-047' and x['Financial Release Fields Supported'] for x in r)==5 and all(x['Supported Effective Date']=='2026-08-24' for x in r if x['Bank ID']=='SB-047' and x['Financial Release Fields Supported']))
 maya=next(x for x in r if x['Record ID']=='REC6-7A16C98A3AEA7FB7')
 check('Maya source-supported date correction preserves imported original date',maya['Stored Effective Date']=='2026-04-01' and maya['Supported Effective Date']=='2026-05-01' and maya['Supporting Bank Source']['Official Source URL']=='https://www.mayabank.ph/savings/' and 'Wallet is not' in maya['Proposed Decision'])
 check('No fee effective date invented to clear release gate',all(x['Financial Release Fields Supported'] is False and x['Conditional Operational Eligibility'] is False for x in f))
 check('Genuine zero and unknown fee values remain distinct',any(x.get('Value')==0 for x in f) and any(x.get('Value') is None for x in f))
 ew=[x for x in r if x.get('Attribute')=='Interest Rate' and x['Bank ID']=='SB-016']
 check('EW dated window does not turn tax-p.a. wording into rate basis',len(ew)==12 and all(x['Supported Effective Date']=='2026-11-24' and x['Supported Expiration Date']=='2026-12-01' and x['Rate Period']=='UNKNOWN' and not x['Conditional Operational Eligibility'] for x in ew))
 may=[x for x in r if x.get('Document Version (not effective date)')=='February 2026']
 check('Maybank document version is not financial effective date',len(may)==7 and all(x['Supported Effective Date'] is None for x in may))
 check('Every conditional rate depends on a supported product and bank',all(pr[x['Product ID']]['Conditional Operational Eligibility'] and br[x['Bank ID']]['Operating Evidence Supported'] for x in r if x['Conditional Operational Eligibility']))
 check('Services35 are consolidated unique bank/category keys',len(s)==35 and len({(x['Bank ID'],x['Service ID']) for x in s})==35)
 check('Services reference supporting named products and valid categories',all(x['Service ID'] in old.TAX and all(pid in pr and pr[pid]['Bank ID']==x['Bank ID'] and pr[pid]['Service Category ID']==x['Service ID'] for pid in x['Supporting Product IDs']) for x in s))
 check('All33 conditional services have exact native bank/service parents',sum(x['Conditional Operational Eligibility'] for x in s)==33 and all(any(y['stage_id']==x['Source Stage ID'] and y['bank_id']==x['Bank ID'] and y['service_id']==x['Service ID'] for y in old.TABLE['sb_stage_service_evidence']) for x in s if x['Conditional Operational Eligibility']))
 check('Recovered13 rows match original recorded checksum URL and summary',len(data('legacy_recovery'))==13 and all(x['Recorded SHA256 Matches'] and x['URL Matches'] and x['Summary Matches'] for x in data('legacy_recovery')))
 check('Recovered file is byte-identical to a preserved original',sha(OUT/'evidence/recovered/official_evidence.json')=='5b7cf990d35e7860e6ecc7d7fcc59f50b8314b71f4d25c481c1b0541ec136a73')
 check('All298 candidates have stable unique identities',len(c)==298 and len({x['Candidate ID'] for x in c})==298)
 labels={'Ready for Human Review','Requires Additional Evidence','Conflicting Information','Historical','Expired','Not Publicly Disclosed','Not Applicable','Rejected'}
 check('All candidate states use the approved vocabulary',all(x['Review Status'] in labels for x in c))
 fields=['Reviewer Approval','Reviewer Identity','Actual Verification Date','Proposed Valid From','Proposed Valid Until','Validity Approval','Reviewer Remarks','Proposed Validity Period','Actual Validity Approval']
 check('All actual human/validity decisions remain blank',all(all(x.get(k) is None for k in fields) for x in c))
 check('No candidate evidence auto-promoted and no actual release flags',all(x['Evidence Status']=='CORROBORATED' and x['Actual Operational Eligibility'] is False and x['Actual Recommendation Eligibility'] is False for x in c))
 check('Conditional counts are graph-filtered by record type',collections.Counter(x['Entity Type'] for x in c if x['Conditional Operational Eligibility'])=={'BANK':34,'PROFILE':34,'PRODUCT':54,'SERVICE':33,'RATE':6})
 check('Every proposed value and source summary can be reviewed per record',all(x.get('Proposed Operational Value') is not None and x.get('Official Source URL') and x.get('Archive SHA256') and x.get('Proposed Decision') for x in c))
 failures=[]
 for h in SOURCES.values():
  for pk,hk in [('Archive_File','Archive_SHA256'),('Text_File','Text_SHA256')]:
   if h.get(pk) and sha(APP/h[pk])!=h.get(hk):failures.append(h['Evidence_ID'])
 check('All98 source entries preserve valid retained byte/text hashes',not failures,{'Sources':len(SOURCES),'Bad':failures})
 check('79 prior captures reused with original access timestamps',sum(x['Reuse'].startswith('UNCHANGED') for x in SOURCES.values())==79 and all(x['Access_UTC'] for x in SOURCES.values()))
 check('Three inaccessible alternatives do not acquire fake evidence',sum(x.get('Fetch_Result')!='HTTP_200_PARSEABLE' for x in SOURCES.values())==3 and all(not x.get('Archive_SHA256') for x in SOURCES.values() if x.get('Fetch_Result')!='HTTP_200_PARSEABLE'))
 metrics=data('COMPLETENESS_METRICS')
 prior=read(P10/'cleaned/COMPLETENESS_METRICS.json')
 check('Frozen overall completeness uses identical Phase10 denominators',all(r['Fixed Cells']==p['Profile Cell Denominator'] and r['Populated Cells']==p['Populated Profile Cells'] and r['Phase10A Field Completeness']==p['Phase10 Field Completeness'] for r,p in zip(metrics['fixed_overall_profiles'],prior['fixed_profiles'])))
 check('Targeted field completeness recomputes explicit cell fractions',all(x['Cell Denominator']>0 and x['Phase10A Field Completeness']==x['Substantive Cells']/x['Cell Denominator'] for x in metrics['targeted_field_profiles']))
 for item in read(OUT/'validation/WORKBOOK_INVENTORY.json'):
  with zipfile.ZipFile(OUT/item['File']) as z:check(item['File']+' valid ZIP/XML container',z.testzip() is None)
  w=load_workbook(OUT/item['File'],read_only=False,data_only=False)
  check(item['File']+' exact sheet counts/formula safety/styles',item['Sheets']=={s.title:s.max_row-1 for s in w} and all(s.freeze_panes=='A2' and s.auto_filter.ref for s in w) and all(cell.data_type!='f' for s in w for row in s for cell in row))
  for sheet in w:
   headings={cell.value:i for i,cell in enumerate(sheet[1])}
   if 'Reviewer Approval' in headings:
    check(item['File']+'/'+sheet.title+' approval cells genuinely blank',all(all(row[headings[k]].value is None for k in fields if k in headings) for row in sheet.iter_rows(min_row=2)))
  w.close()
  with (OUT/'csv'/item['File'].replace('.xlsx','.csv')).open(encoding='utf-8',newline='') as f:csvrows=list(csv.DictReader(f))
  check(item['File']+' UTF8 principal-sheet CSV row count',len(csvrows)==list(item['Sheets'].values())[1])
def native():
 b={r['Bank ID']:r for r in data('bank_verification')};products={r['Product ID']:r for r in data('products')};rates=[r for r in data('rates') if r['Financial Release Fields Supported']]
 with isolated() as name,connect(name) as c:
  check('Native rehearsal uses random disposable database',name.startswith('satisbank_sp9_test_'))
  loader.migrate(c);loader.import_package(c);baseline=fingerprint(c);today=scalar(c,'SELECT CURRENT_DATE()')
  check('Isolated server date consistent with client research date',today==ASOF)
  source_ids=[]
  def evidence(bid,scope):
   eid=loader.insert(c,'sb_source_evidence',{'source_url':'https://example.invalid/phase10a-isolated-only','subject_bank_id':bid,'evidence_scope':scope,'verification_status':'VERIFIED','evidence_summary':'ISOLATED GRAPH REHEARSAL; FICTIONAL APPROVAL ONLY; NO HUMAN REVIEW CLAIM','reviewed_by':'ISOLATED_A10A_NOT_REAL','verified_on':today,'valid_until':today+datetime.timedelta(days=1)})
   source_ids.append(eid);return eid
  for bid,pid in [('SB-047','PRD-0036'),('SB-045','PRD-0032')]:
   p=products[pid]
   sql(c,"UPDATE sb_bank_identities SET current_operating_status='CONFIRMED_ACTIVE' WHERE bank_id=%s",(bid,))
   sql(c,'INSERT INTO sb_operational_banks(bank_id,verified_on,valid_until,evidence_id) VALUES(%s,%s,%s,%s)',(bid,today,today+datetime.timedelta(days=1),evidence(bid,'CURRENT_BANK_OPERATION')))
   sql(c,'INSERT INTO sb_operational_profiles(bank_id,stage_id,profile_json,evidence_id) VALUES(%s,%s,%s,%s)',(bid,old.BANKS[bid]['stage_id'],json.dumps({'test':'ISOLATED ONLY','canonical_name':b[bid]['Canonical Bank Name']}),evidence(bid,'PROFILE_INFORMATION')))
   sql(c,'INSERT INTO sb_operational_products(product_id,bank_id,stage_id,product_name,service_id,verified_on,valid_until,evidence_id) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)',(pid,bid,p['Source Stage ID'],p['Official Product Name'],p['Service Category ID'],today,today+datetime.timedelta(days=1),evidence(bid,'PRODUCT_TERMS')))
   service=next(s for s in data('services') if s['Bank ID']==bid and s['Service ID']==p['Service Category ID'])
   sql(c,"INSERT INTO sb_operational_services(bank_id,service_id,stage_id,availability,verified_on,valid_until,evidence_id) VALUES(%s,%s,%s,'Available',%s,%s,%s)",(bid,p['Service Category ID'],service['Source Stage ID'],today,today+datetime.timedelta(days=1),evidence(bid,'SERVICE_AVAILABILITY')))
  for r in rates:
   p=products[r['Product ID']]
   sql(c,"""INSERT INTO sb_operational_rates(rate_id,bank_id,product_id,service_id,stage_id,scope_type,currency,disclosure_status,conditions_raw,effective_date,verified_on,valid_until,evidence_id,published_rate_raw,rate_period,rate_unit,annual_rate,tier_raw)
    VALUES(%s,%s,%s,%s,%s,'PRODUCT','PHP','NUMERIC',%s,%s,%s,%s,%s,%s,'ANNUAL','PERCENTAGE_POINTS',%s,%s)""",(r['Record ID'],r['Bank ID'],r['Product ID'],p['Service Category ID'],r['Source Stage ID'],r['Conditions'],r['Supported Effective Date'],today,today+datetime.timedelta(days=1),evidence(r['Bank ID'],'RATE_TERMS'),r['Published Terms'],r['Value'],str(r['Amount Or Balance Tier'])))
  c.commit()
  check('Native proposed graphs expose2banks2products2services6rates',all(scalar(c,'SELECT COUNT(*) FROM '+table)==n for table,n in [('sb_public_banks',2),('sb_public_products',2),('sb_public_services',2),('sb_public_rates',6)]))
  check('No fee without explicit financial dates is rehearsed as eligible',scalar(c,'SELECT COUNT(*) FROM sb_public_fees')==0)
  fixture=fingerprint(c)
  rejects('Native duplicate candidate rate rejected',c,lambda:sql(c,'INSERT INTO sb_operational_rates SELECT * FROM sb_operational_rates LIMIT 1'))
  check('Rejected duplicate leaves every fixture row intact',fingerprint(c)==fixture)
  rejects('Native wrong-bank product ownership rejected',c,lambda:sql(c,"UPDATE sb_operational_rates SET product_id='PRD-0032' WHERE bank_id='SB-047'"))
  rejects('Native unreviewed source-status release rejected',c,lambda:sql(c,"UPDATE sb_operational_rates SET evidence_status='CORROBORATED'"))
  rejects('Native invalid category rejected',c,lambda:sql(c,"UPDATE sb_operational_products SET service_id='SVC_UNKNOWN'"))
  sys.path.insert(0,str(APP));import module_data as module
  from recommendation_engine import financial_matches
  inputs={k:module.recommendation_rows(c,v) for k,v in [('products','sb_public_products'),('rates','sb_public_rates'),('fees','sb_public_fees')]}
  criteria=[{'kind':'service','service':'SVC_SAVINGS','key':'service:SVC_SAVINGS'},{'kind':'financial','key':'savings_rate'}]
  check('Real engine does not compare savings against TD to fabricate relative scores',not financial_matches(inputs,{'SB-045','SB-047'},criteria,today).get('savings_rate'))
  sql(c,"UPDATE sb_operational_rates SET effective_date=NULL")
  bad={**inputs,'rates':module.recommendation_rows(c,'sb_public_rates')}
  check('Real engine still rejects undated financial inputs',not financial_matches(bad,{'SB-045','SB-047'},criteria,today).get('savings_rate'))
  c.rollback();check('Undated test rollback restores exact approved-fixture values',fingerprint(c)==fixture)
  fk=helpers.foreign_keys(c);write(OUT/'validation/NATIVE_CANDIDATE_FKS.json',fk);check('All97 native candidate FK relationships have zero orphans',len(fk)==97 and all(x['orphans']==0 for x in fk))
  # Remove only fictional graphs from the disposable schema, then compare all original data fingerprints.
  for table in ['sb_operational_rates','sb_operational_services','sb_operational_products','sb_operational_profiles','sb_operational_banks']:sql(c,'DELETE FROM '+table)
  for eid in source_ids:sql(c,'DELETE FROM sb_source_evidence WHERE evidence_id=%s',(eid,))
  for bid in ['SB-045','SB-047']:sql(c,'UPDATE sb_bank_identities SET current_operating_status=%s WHERE bank_id=%s',(old.BANKS[bid]['current_operating_status'],bid))
  c.commit();check('Candidate graph rollback restores all pre-fixture records and definitions',fingerprint(c)==baseline)
def integrity():
 baseline=read(OUT/'validation/BASELINE.json')
 with connect() as c:
  readonly(c);actual=fingerprint(c);fks=helpers.foreign_keys(c);c.rollback()
 check('Live records schema and views equal accepted Phase10 and fresh baseline',actual==baseline['objects'])
 check('All97 live FK relationships remain orphan-free',len(fks)==97 and all(x['orphans']==0 for x in fks))
 write(OUT/'validation/FINAL_LIVE_FKS.json',fks)
 check('Protected live account identity and taxonomy counts preserved',all(actual[t]['records']==n for t,n in [('users',8),('user_preferences',2),('sb_saved_banks',2),('sb_saved_comparisons',1),('sb_bank_identities',49),('sb_service_categories',17)]))
 check('All live operational tables and release views still empty',all(info['records']==0 for n,info in actual.items() if n.startswith('sb_operational_') or info['kind']=='VIEW'))
 write(OUT/'validation/FINAL_LIVE_INTEGRITY.json',{'objects':actual,'live_writes':False,'phase10_exact_match':True})
def main():
 try:artifacts();native();integrity()
 except Exception as e:RESULTS.append({'check':'Unexpected validation exception','result':'FAIL','detail':{'type':type(e).__name__,'frames':[(Path(f.filename).name,f.lineno,f.name) for f in traceback.extract_tb(e.__traceback__)]}})
 report={'passed':sum(x['result']=='PASS' for x in RESULTS),'failed':sum(x['result']=='FAIL' for x in RESULTS),'results':RESULTS,'scope':'Phase10A public-evidence/output acceptance, full native bank/profile/product/service/rate graphs in disposable DB with explicit fictional approvals, SELECT-only live integrity'}
 write(OUT/'validation/PHASE10A_TEST_RESULTS.json',report)
 with (OUT/'validation/PHASE10A_TEST_RESULTS.csv').open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=['check','result','detail']);w.writeheader();w.writerows({**r,'detail':json.dumps(r['detail'],default=str)} for r in RESULTS)
 print(json.dumps({'passed':report['passed'],'failed':report['failed'],'failures':[x for x in RESULTS if x['result']=='FAIL']}),flush=True)
 if report['failed']:raise SystemExit(1)
if __name__=='__main__':main()
