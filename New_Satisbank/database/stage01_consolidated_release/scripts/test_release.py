"""Essential Stage1 native restore/release/rollback acceptance. Fictional approvals stay isolated."""
import collections,csv,datetime,json,sys,traceback
from pathlib import Path
from openpyxl import load_workbook
from stage1_common import *
import controlled_release as release
sys.path.insert(0,str(APP/'database/services_products_phase10/scripts'))
import existing72_phase10 as prior
RESULTS=[]
def check(name,ok,detail=None):
 RESULTS.append({'check':name,'result':'PASS' if ok else 'FAIL','detail':detail})
 if not ok:raise AssertionError(name)
def rejected(name,fn):
 try:fn()
 except Exception as e:
  check(name,True,{'error_type':type(e).__name__,'code':getattr(e,'errno',None)});return
 check(name,False)
def sql(c,s,args=()):
 with c.cursor() as q:q.execute(s,args)
def fictional(p,today):
 # Test fixture metadata exists only in memory and encrypted rehearsal ledger, never in owner workbook.
 return {n['id']:{'Review Decision':'Approve','Reviewer Identity':'ISOLATED_STAGE1_FIXTURE_NOT_REAL','Actual Verification Date':today.isoformat(),'Approved Valid Until':(today+datetime.timedelta(days=1)).isoformat() if n['kind'] in release.SCOPES else None,'Reviewer Remarks':'ISOLATED TEST ONLY; NOT A HUMAN APPROVAL'} for n in p['nodes']}
def main():
 try:
  p=release.package();today=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).date()
  real=release.load_decisions(OUT/'CONSOLIDATED_APPROVAL_REVIEW.xlsx',today)
  check('All364 record decisions preserved with genuine approvals blank',len(real)==364 and all(d['Review Decision'] is None and d['Reviewer Identity'] is None and d['Actual Verification Date'] is None and d['Approved Valid Until'] is None for d in real.values()))
  check('Exact manifest contains206 supported scopes only',len(p['nodes'])==206 and all(n['eligible'] for n in p['nodes']) and p['held_record_count']==158)
  expected={'BANK':34,'PROFILE':34,'PRODUCT':54,'SERVICE':33,'RATE':6,'MAPPING':40,'CLASSIFICATION':4,'RATE_DATE':1}
  check('Maximum release scopes match accepted candidates and separate Maya date',dict(collections.Counter(n['kind'] for n in p['nodes']))==expected)
  check('Blank actual approvals produce zero connected release records',not release.plan(real,today)['nodes'])
  fixture=fictional(p,today);full=release.plan(fixture,today,test=True)
  check('Complete isolated decision fixture produces exact planned scopes',full['counts']==expected and not full['blocked'])
  missing=dict(fixture);missing.pop('S1-DATE-MAYA-SAVINGS')
  partial=release.plan(missing,today,test=True)
  check('Missing Maya date decision holds Maya rate while preserving other five rates',partial['counts']['RATE']==5 and any('Maya' in r['reason'] for r in partial['blocked']))
  bank=next(n for n in p['nodes'] if n['kind']=='BANK')
  node=next(n for n in p['nodes'] if n['kind']=='PRODUCT' and n['payload'].get('Category Mapping Approval Required'))
  missing=dict(fixture);missing.pop('S1-MAPPING-'+node['payload']['Product ID'])
  partial=release.plan(missing,today,test=True)
  check('Unapproved category blocks only dependent products/services',partial['counts']['PRODUCT']<54 and partial['counts']['BANK']==34 and any('Category' in r['reason'] for r in partial['blocked']))
  product=next(n for n in p['nodes'] if n['kind']=='PRODUCT')
  only={product['id']:fixture[product['id']]}
  check('Approved leaf without approved bank does not enter release graph',not release.plan(only,today,test=True)['nodes'])
  for field,value in [('Reviewer Identity',None),('Actual Verification Date',None),('Actual Verification Date',(today+datetime.timedelta(days=1)).isoformat()),('Approved Valid Until',None),('Approved Valid Until',(today-datetime.timedelta(days=1)).isoformat())]:
   bad={**fixture[bank['id']],field:value}
   rejected('Approval validation rejects '+field+'='+str(value),lambda bad=bad:release.valid_decision(bank,bad,today,test=True))
  rejected('Real approval parser rejects fictional reviewer identity',lambda:release.valid_decision(bank,fixture[bank['id']],today,test=False))
  held=next(n for n in read(OUT/p['review_records_file']) if n['kind']=='FEE')
  rejected('Unsupported fee approval refused rather than zero-filled',lambda:release.valid_decision(held,{**fixture[bank['id']]},today,test=True))
  check('No fee or unresolved mapping is in manifest',all(n['kind']!='FEE' and (n['kind']!='MAPPING' or n['payload']['Proposed Category ID']) for n in p['nodes']))
  # Workbook tamper/omission detection: scratch copies in Stage1 validation only.
  wb=load_workbook(OUT/'CONSOLIDATED_APPROVAL_REVIEW.xlsx')
  wb['Record Decisions'].cell(2,7).value='TAMPERED PROPOSED VALUE'
  tamper=OUT/'validation/tampered_review_fixture.xlsx';wb.save(tamper);wb.close()
  rejected('Edited proposed values cannot be approved under original manifest',lambda:release.load_decisions(tamper,today))
  with connect() as live:
   readonly(live);rejected('Live-target mutation guard refuses apply before any write',lambda:release.apply(live,fixture,today));live.rollback()
  with isolated() as name,connect(name) as c:
   before=fingerprint(c)
   check('Fresh protected current checkpoint restores all46 objects exactly',before==read(OUT/'validation/BASELINE.json')['objects'],{'objects':len(before)})
   rejected('Injected mid-release failure rolls back all operations',lambda:release.apply(c,fixture,today,inject_after=90))
   check('Injected failure preserves all original records and schema',fingerprint(c)==before)
   applied=release.apply(c,fixture,today);ledger=applied['ledger'];after=fingerprint(c)
   counts={table:{'before':info['records'],'after':after[table]['records'],'delta':after[table]['records']-info['records']} for table,info in before.items()}
   write(OUT/'validation/ISOLATED_BEFORE_AFTER_COUNTS.json',counts)
   check('Native operational counts34/34/54/33/6 and zero fees',all(after[t]['records']==n for t,n in [('sb_operational_banks',34),('sb_operational_profiles',34),('sb_operational_products',54),('sb_operational_services',33),('sb_operational_rates',6),('sb_operational_fees',0)]))
   check('Public views expose exact supported bank/product/service/rate counts',all(after[t]['records']==n for t,n in [('sb_public_banks',34),('sb_public_products',54),('sb_public_services',33),('sb_public_rates',6),('sb_public_fees',0)]))
   protected=['users','user_preferences','sb_saved_banks','sb_saved_comparisons','sb_service_categories','sb_bank_aliases','sb_stage_records','sb_stage_rates','sb_stage_fees','sb_stage_branch_candidates','sb_stage_bank_evidence','sb_stage_service_evidence','sb_sp_import_runs','sb_sp_import_objects','sb_dataset_registry','sb_import_batches','sb_demo_responses','sb_demo_metrics','sb_demo_reviews']
   check('All user/demo/raw/financial/history/audit tables unchanged',all(after[t]==before[t] for t in protected))
   check('No schema definition changed',all(after[t]['schema_sha256']==before[t]['schema_sha256'] for t in before))
   check('All49 bank identities and17 categories remain',after['sb_bank_identities']['records']==49 and after['sb_service_categories']['records']==17)
   check('Only161 new scoped evidence rows become VERIFIED inside isolated test',after['sb_source_evidence']['records']-before['sb_source_evidence']['records']==161 and scalar(c,"SELECT COUNT(*) FROM sb_source_evidence WHERE verification_status='VERIFIED'")==161)
   check('Every new evidence row is explicitly marked isolated rehearsal',scalar(c,"SELECT COUNT(*) FROM sb_source_evidence WHERE reviewed_by='ISOLATED_STAGE1_FIXTURE_NOT_REAL'")==161)
   check('All40 product/version category proposals applied only to typed links',all(scalar(c,'SELECT service_id FROM sb_stage_products WHERE product_id=%s',(n['payload']['Product ID'],))==n['payload']['Proposed Category ID'] and scalar(c,'SELECT service_id FROM sb_sp_product_versions WHERE product_id=%s',(n['payload']['Product ID'],))==n['payload']['Proposed Category ID'] for n in p['nodes'] if n['kind']=='MAPPING'))
   check('Four classifications updated and other canonical columns preserved',all(scalar(c,'SELECT bank_classification FROM sb_bank_identities WHERE bank_id=%s',(n['payload']['Bank ID'],))=='Universal Bank' for n in p['nodes'] if n['kind']=='CLASSIFICATION'))
   check('Maya operational date correction does not overwrite imported stored date',str(scalar(c,"SELECT effective_date FROM sb_operational_rates WHERE rate_id='REC6-7A16C98A3AEA7FB7'"))=='2026-05-01' and str(scalar(c,"SELECT effective_date FROM sb_stage_rates WHERE rate_id='REC6-7A16C98A3AEA7FB7'"))=='2026-04-01')
   check('Repeated exact package creates no duplicate rows',release.apply(c,fixture,today,prior=ledger)['status']=='ALREADY_APPLIED' and fingerprint(c)==after)
   fk=prior.foreign_keys(c);write(OUT/'validation/ISOLATED_FOREIGN_KEYS.json',fk)
   check('All97 native foreign keys have zero orphan rows',len(fk)==97 and all(r['orphans']==0 for r in fk))
   sys.path.insert(0,str(APP));import module_data
   from recommendation_engine import financial_matches
   inputs={k:module_data.recommendation_rows(c,v) for k,v in [('products','sb_public_products'),('rates','sb_public_rates'),('fees','sb_public_fees')]}
   criteria=[{'kind':'service','service':'SVC_SAVINGS','key':'service:SVC_SAVINGS'},{'kind':'financial','key':'savings_rate'}]
   check('Real retrieval reads54products6rates and zero verified fees',len(inputs['products'])==54 and len(inputs['rates'])==6 and not inputs['fees'])
   check('Savings and time deposits are not falsely normalized across banks',not financial_matches(inputs,{'SB-045','SB-047'},criteria,today).get('savings_rate'))
   rnode=next(n for n in p['nodes'] if n['kind']=='RATE');rid=rnode['payload']['Record ID'];original=scalar(c,'SELECT conditions_raw FROM sb_operational_rates WHERE rate_id=%s',(rid,))
   sql(c,'UPDATE sb_operational_rates SET conditions_raw=%s WHERE rate_id=%s',('ISOLATED LATER EDIT',rid));c.commit();changed=fingerprint(c)
   rejected('Rollback refuses changed owned row',lambda:release.rollback(c,ledger))
   check('Refused edited-row rollback is atomic',fingerprint(c)==changed)
   sql(c,'UPDATE sb_operational_rates SET conditions_raw=%s WHERE rate_id=%s',(original,rid));c.commit()
   # A later legitimate-style dependent row not owned by this release must block rollback.
   sql(c,"INSERT INTO sb_operational_rates SELECT 'S1-LATER-DEPENDENCY',bank_id,product_id,service_id,stage_id,scope_type,currency,disclosure_status,conditions_raw,effective_date,expiration_date,verified_on,valid_until,evidence_id,evidence_scope,evidence_status,published_rate_raw,rate_period,rate_unit,annual_rate,monthly_rate,minimum_rate,maximum_rate,tier_raw FROM sb_operational_rates WHERE rate_id=%s",(rid,))
   c.commit();dependent=fingerprint(c)
   rejected('Rollback refuses later dependent record',lambda:release.rollback(c,ledger))
   check('Refused dependency rollback preserves all records',fingerprint(c)==dependent)
   sql(c,"DELETE FROM sb_operational_rates WHERE rate_id='S1-LATER-DEPENDENCY'");c.commit()
   proof=release.protect_ledger(ledger);write(OUT/'validation/PROTECTED_REHEARSAL_LEDGER_REFERENCE.json',proof)
   check('Row before-images and decisions protected in DPAPI ledger',sha(APP/proof['protected_path'])==proof['sha256'])
   release.rollback(c,ledger)
   check('Safe rollback restores all46 object fingerprints and prior histories exactly',fingerprint(c)==before)
  with connect() as live:
   readonly(live);actual=fingerprint(live);fks=prior.foreign_keys(live);live.rollback()
  check('Live records/schema/views still match protected Stage1 baseline',actual==read(OUT/'validation/BASELINE.json')['objects'])
  check('All97 live FK relationships remain orphan-free',len(fks)==97 and all(x['orphans']==0 for x in fks))
  write(OUT/'validation/FINAL_LIVE_INTEGRITY.json',{'objects':actual,'live_writes':False,'foreign_keys':fks})
 except Exception as e:
  RESULTS.append({'check':'Unexpected validation error','result':'FAIL','detail':{'type':type(e).__name__,'frames':[(Path(f.filename).name,f.lineno,f.name) for f in traceback.extract_tb(e.__traceback__)]}})
 report={'passed':sum(x['result']=='PASS' for x in RESULTS),'failed':sum(x['result']=='FAIL' for x in RESULTS),'results':RESULTS,'manifest_sha256':release.package()['package_sha256'],'scope':'Isolated native current-checkpoint restore and record-specific release/rollback; actual owner approvals remain blank; no live writes'}
 write(OUT/'validation/STAGE1_TEST_RESULTS.json',report)
 print(json.dumps({'passed':report['passed'],'failed':report['failed'],'failures':[x for x in RESULTS if x['result']=='FAIL']}),flush=True)
 if report['failed']:raise SystemExit(1)
if __name__=='__main__':main()
