"""Native acceptance of corrected Stage1 scope and genuine-review writer; no live writes."""
import copy,datetime,json,traceback
from pathlib import Path
import final_release as r
from final_release_support import *
RESULTS=[]
def check(name,condition,detail=None):
 RESULTS.append({'check':name,'result':'PASS' if condition else 'FAIL','detail':detail})
 if not condition:raise AssertionError(name)
def reject(name,fn):
 try:fn()
 except Exception as e:check(name,True,{'error_type':type(e).__name__,'sql_errno':getattr(e,'errno',None)});return
 check(name,False)
def sql(c,s,args=()):
 with c.cursor() as q:q.execute(s,args)
def mutated(m,fn):
 value=copy.deepcopy(m);fn(value);value['manifest_sha256']=jhash({k:v for k,v in value.items() if k!='manifest_sha256'});return value
def main():
 try:
  m=r.validate_manifest();selected=read(VALIDATION/'SELECTED_CHECKPOINT.json');checkpoint=APP/selected['baseline_file'];base=read(checkpoint)
  check('Original reviewed package hash preserved',m['original_reviewed_package_sha256']=='1de18b2707ae03fc7217ea6bca2bb3fd70cfa902f6eefaa6a69e6529fa7baf6e')
  check('197 connected approved decisions;153 operational records',len(m['nodes'])==197 and sum(v for k,v in r.EXPECTED.items() if k in r.prior.SCOPES)==153)
  check('Nine former supported decisions held;158 unsupported scopes remain pending',len(m['excluded_supported_records'])==9 and m['previously_unsupported_scopes_remain_pending']==158)
  check('Five held products and all Maya approvals absent',not any(n['payload'].get('Product ID') in r.HELD_PRODUCTS for n in m['nodes'] if n['kind']=='PRODUCT') and all(n['kind']!='RATE_DATE' and (n['kind']!='RATE' or n['payload']['Bank ID']=='SB-047') for n in m['nodes']))
  check('Actual owner review date and approved validity recorded',all(n['approval']['reviewer']=='Priencethom' and n['approval']['review_date']=='2026-11-29' and n['approval']['valid_until']==('2026-12-06' if n['kind']=='RATE' else '2026-12-29' if n['kind'] in r.prior.SCOPES else None) for n in m['nodes']))
  check('Live deployment approval remains explicitly absent',m['final_deployment_approval'] is False and not (ROOT/'ACTUAL_DEPLOYMENT_APPROVAL.json').exists())
  if (ROOT/'FINAL_DEPLOYMENT_PACKET.json').exists():
   reject('False/null deployment approval template cannot authorize release',lambda:r.authorization(ROOT/'FINAL_DEPLOYMENT_PACKET.json',ROOT/'DEPLOYMENT_APPROVAL_TEMPLATE.json',m))
  reject('Tampered manifest refused',lambda:r.validate_manifest({**m,'reviewer':'Other'}))
  for label,edit in [
   ('Fictional reviewer',lambda v:v['nodes'][0]['approval'].update(reviewer='ISOLATED_FIXTURE')),
   ('Missing actual date',lambda v:v['nodes'][0]['approval'].update(review_date=None)),
   ('Wrong record-specific approval',lambda v:v['nodes'][0]['approval'].update(record_specific_scope='OTHER')),
   ('Overextended validity',lambda v:v['nodes'][0]['approval'].update(valid_until='2027-12-29')),
   ('Rehearsal approval origin',lambda v:v['nodes'][0]['approval'].update(origin='ISOLATED_REHEARSAL'))]:
   def bad(edit=edit):
    value=copy.deepcopy(m);edit(value)
    for n in value['nodes']:n['sha256']=jhash({k:v for k,v in n.items() if k!='sha256'})
    value['manifest_sha256']=jhash({k:v for k,v in value.items() if k!='manifest_sha256'});r.validate_manifest(value)
   reject(label+' refused even with recomputed hashes',bad)
  reject('Expired operational approvals refuse release',lambda:r.validate_manifest(asof=datetime.date(2026,12,7)))
  product_nodes=[n for n in m['nodes'] if n['kind']=='PRODUCT' and n['payload']['Bank ID']=='SB-023']
  check('Nine Metrobank products use bounded product-specific evidence',len(product_nodes)==9 and all(n['payload'].get('Evidence Extraction Scope') for n in product_nodes))
  check('Tonik fresh source archive pinned; unchanged base rates and conditions preserved',all(n['payload']['Schedule Base Rates Confirmed']=={'6':4.,'9':3.5,'12':3.5,'18':3.5,'24':3.5} and n['payload']['Conditions'] for n in m['nodes'] if n['kind']=='RATE'))
  check('Unsupported Tonik cap excluded;conditional bonus kept separate from numeric base',all(json.loads(n['payload']['Amount Or Balance Tier'])['Eligible_Balance_Cap'] is None and json.loads(n['payload']['Conditions'])['Conditional_Bonus_Percent']==1 and '10,000' in json.loads(n['payload']['Conditions'])['Bonus_Eligibility'] for n in m['nodes'] if n['kind']=='RATE'))
  with connect() as c:
   readonly(c)
   reject('Rehearsal entry refuses live target',lambda:r.apply(c))
   reject('Live entry refuses missing final deployment permission',lambda:r.apply(c,'LIVE_RELEASE'))
   c.rollback()
  with restored_checkpoint(checkpoint) as name,connect(name) as c:
   before=fingerprint(c);c.rollback()
   check('Fresh protected checkpoint restores all46 objects exactly',before==base['objects'] and len(before)==46)
   write(VALIDATION/'RESTORE_PROOF.json',{'checkpoint_file':checkpoint.relative_to(APP).as_posix(),'checkpoint_sha256':sha(checkpoint),'restored_all_objects':True,'object_count':len(before),'restored_utc':stamp(),'database_scope':'ISOLATED_ONLY','dropped_after_tests':True})
   with release_locks(c):
    check('Both import/release locks owned before final baseline verification',all(scalar(c,'SELECT IS_USED_LOCK(%s)',(lock,))==scalar(c,'SELECT CONNECTION_ID()') for lock in LOCKS))
    with connect(name) as other:
     check('Concurrent release lock refused',scalar(other,'SELECT GET_LOCK(%s,0)',(LOCKS[0],))==0)
    with application_read_barrier(name) as barrier:
     check('All account tables protected by independent read barrier',ACCOUNT_TABLES<=set(barrier['protected_tables']))
     with connect(name) as other:
      sql(other,'SET SESSION lock_wait_timeout=1')
      try:sql(other,'UPDATE users SET address=address LIMIT 1')
      except Exception as e:check('Concurrent application write blocked by read barrier',getattr(e,'errno',None)==1205)
      else:check('Concurrent application write blocked by read barrier',False)
      other.rollback()
     check('Final baseline under locks/barrier matches restored checkpoint',fingerprint(c)==before);c.rollback()
     reject('Injected failure rolls back entire corrected subset',lambda:r.apply(c,inject_after=90))
     check('Injected failure preserves all46 fingerprints',fingerprint(c)==before);c.rollback()
     result=r.apply(c);ledger=result['ledger'];after=fingerprint(c);c.rollback()
     check('Corrected native release and validation complete',result['status']=='ISOLATED_REHEARSAL_APPLIED' and result['validation']['original_records_preserved'])
     write(VALIDATION/'ISOLATED_BEFORE_AFTER_COUNTS.json',{k:{'before':v['records'],'after':after[k]['records'],'delta':after[k]['records']-v['records']} for k,v in before.items()})
     write(VALIDATION/'ISOLATED_FOREIGN_KEYS.json',result['validation']['foreign_keys'])
     check('Public views expose34banks49products31services5rates0fees',all(after[t]['records']==n for t,n in [('sb_public_banks',34),('sb_public_products',49),('sb_public_services',31),('sb_public_rates',5),('sb_public_fees',0)]))
     check('All existing users/preferences/saved banks/comparisons unchanged',all(after[t]==before[t] for t in ACCOUNT_TABLES))
     check('All49banks17categories retained; no schema changes',after['sb_bank_identities']['records']==49 and after['sb_service_categories']['records']==17 and all(after[t]['schema_sha256']==before[t]['schema_sha256'] for t in before))
     check('153 new scoped evidence records; old publication evidence retained',after['sb_source_evidence']['records']-before['sb_source_evidence']['records']==153 and scalar(c,"SELECT COUNT(*) FROM sb_source_evidence WHERE verification_status='CORROBORATED'")==1946)
     check('Every rehearsal evidence row is marked isolated; genuine owner decisions remain distinct',scalar(c,"SELECT COUNT(*) FROM sb_source_evidence WHERE JSON_UNQUOTE(JSON_EXTRACT(evidence_summary,'$.execution_scope'))='ISOLATED_REHEARSAL' AND reviewed_by='Priencethom'")==153)
     check('No Maya rate or held product in public views',scalar(c,"SELECT COUNT(*) FROM sb_public_rates WHERE bank_id='SB-045'")==0 and all(scalar(c,'SELECT COUNT(*) FROM sb_public_products WHERE product_id=%s',(pid,))==0 for pid in r.HELD_PRODUCTS))
     check('BDO Network canonical and profile class agree as Thrift Bank',scalar(c,"SELECT bank_classification FROM sb_bank_identities WHERE bank_id='SB-006'")=='Thrift Bank' and scalar(c,"SELECT JSON_UNQUOTE(JSON_EXTRACT(profile_json,'$.classification')) FROM sb_operational_profiles WHERE bank_id='SB-006'")=='Thrift Bank')
     check('All40 approved mappings applied to both typed tables',all(scalar(c,'SELECT service_id FROM sb_stage_products WHERE product_id=%s',(n['payload']['Product ID'],))==n['payload']['Proposed Category ID'] and scalar(c,'SELECT service_id FROM sb_sp_product_versions WHERE product_id=%s',(n['payload']['Product ID'],))==n['payload']['Proposed Category ID'] for n in m['nodes'] if n['kind']=='MAPPING'))
     check('Held PSBank category remains untouched',scalar(c,"SELECT service_id FROM sb_stage_products WHERE product_id='PRD-0604'")=='SVC_SAVINGS')
     check('All97 foreign keys remain valid',len(result['validation']['foreign_keys'])==97 and all(x['orphan_rows']==0 for x in result['validation']['foreign_keys']))
     import sys
     sys.path.insert(0,str(APP));import module_data
     from recommendation_engine import financial_matches
     inputs={k:module_data.recommendation_rows(c,v) for k,v in [('products','sb_public_products'),('rates','sb_public_rates'),('fees','sb_public_fees')]}
     check('Existing application retrieval sees49products5rates0fees',len(inputs['products'])==49 and len(inputs['rates'])==5 and not inputs['fees'])
     criteria=[{'kind':'service','service':'SVC_SAVINGS','key':'service:SVC_SAVINGS'},{'kind':'financial','key':'savings_rate'}]
     check('No unverified or incomparable financial values enter savings recommendations',not financial_matches(inputs,{'SB-045','SB-047'},criteria,r.today()).get('savings_rate'))
     check('Replaying exact protected ledger creates no duplicates',r.apply(c,prior_ledger=ledger)['status']=='ALREADY_APPLIED' and fingerprint(c)==after);c.rollback()
     reject('Reimport without prior ledger refuses duplicate release',lambda:r.apply(c))
     c.rollback();sql(c,"UPDATE sb_operational_rates SET conditions_raw='LATER ISOLATED EDIT' LIMIT 1");c.commit()
     reject('Rollback refuses later edits to release-owned data',lambda:r.rollback_isolated(c,ledger))
     rateop=next(op for op in ledger['ops'] if op['table']=='sb_operational_rates')
     sql(c,'UPDATE sb_operational_rates SET conditions_raw=%s WHERE rate_id=%s',(rateop['after']['conditions_raw'],rateop['after']['rate_id']));c.commit()
     sql(c,"INSERT INTO sb_operational_rates SELECT 'S1-LATER-DEPENDENCY',bank_id,product_id,service_id,stage_id,scope_type,currency,disclosure_status,conditions_raw,effective_date,expiration_date,verified_on,valid_until,evidence_id,evidence_scope,evidence_status,published_rate_raw,rate_period,rate_unit,annual_rate,monthly_rate,minimum_rate,maximum_rate,tier_raw FROM sb_operational_rates WHERE rate_id=%s",(rateop['after']['rate_id'],));c.commit();dependent=fingerprint(c);c.rollback()
     reject('Rollback refuses later unowned dependent record',lambda:r.rollback_isolated(c,ledger))
     check('Refused dependency rollback is atomic',fingerprint(c)==dependent);c.rollback()
     sql(c,"DELETE FROM sb_operational_rates WHERE rate_id='S1-LATER-DEPENDENCY'");c.commit()
     ref=protect(ledger,'final_isolated_rehearsal_ledger')
     check('Protected rehearsal ledger roundtrip verified',unprotect(ref)['execution_scope']=='ISOLATED_REHEARSAL')
     check('All197 genuine record decisions retained in protected ledger; no invented final approval',len(ledger['record_specific_owner_decisions'])==197 and 'actual_final_deployment_approval' not in ledger)
     reject('Rehearsal ledger cannot impersonate live replay ownership',lambda:r.apply(c,prior_ledger={**ledger,'execution_scope':'LIVE_RELEASE'}))
     reject('Rehearsal ledger cannot be used as live rollback ledger',lambda:r.undo(c,ledger,'LIVE_RELEASE'))
     write(VALIDATION/'REHEARSAL_LEDGER_REFERENCE.json',ref)
     r.rollback_isolated(c,ledger)
     check('Corrected release rollback restores all46 original fingerprints',fingerprint(c)==before);c.rollback()
    with connect(name) as other:
     sql(other,'SET SESSION lock_wait_timeout=1');sql(other,'UPDATE users SET address=address LIMIT 1');other.rollback()
    check('Read barrier released after protected section',True)
  with connect() as c:
   readonly(c);actual=fingerprint(c);fks=all_foreign_keys(c);c.rollback()
  check('Live database entirely unchanged from fresh protected baseline',actual==base['objects'])
  check('All97 live foreign keys remain orphan free',len(fks)==97 and all(x['orphan_rows']==0 for x in fks))
  write(VALIDATION/'FINAL_LIVE_INTEGRITY.json',{'objects':actual,'foreign_keys':fks,'live_writes':False,'checked_utc':stamp()})
 except Exception as e:
  RESULTS.append({'check':'Unexpected validation error','result':'FAIL','detail':{'type':type(e).__name__,'message':str(e)[:180] if not hasattr(e,'errno') else 'Native database validation error','errno':getattr(e,'errno',None),'frames':[(Path(f.filename).name,f.lineno,f.name) for f in traceback.extract_tb(e.__traceback__)]}})
 report={'passed':sum(x['result']=='PASS' for x in RESULTS),'failed':sum(x['result']=='FAIL' for x in RESULTS),'results':RESULTS,'manifest_sha256':read(r.MANIFEST)['manifest_sha256'],'writer_sha256':sha(Path(r.__file__)),'support_sha256':sha(Path(__file__).with_name('final_release_support.py')),'execution_scope':'ISOLATED_REHEARSAL','genuine_owner_review_used':True,'live_changes_executed':False,'tested_utc':stamp()}
 write(VALIDATION/'FINAL_RELEASE_TEST_RESULTS.json',report);print(json.dumps({k:report[k] for k in ['passed','failed']}));print(json.dumps([r for r in RESULTS if r['result']=='FAIL']))
 if report['failed']:raise SystemExit(1)
if __name__=='__main__':main()
