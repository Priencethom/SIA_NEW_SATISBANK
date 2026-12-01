"""Authorized B/BM05/CS09 import. No Stage1 promotion, new tables or user mutations.

Default is a rolled-back dry run. --apply performs the explicitly authorized local import.
"""
import argparse,csv,datetime,hashlib,io,json,re,sys,zipfile
from decimal import Decimal
from pathlib import Path
APP=Path(__file__).resolve().parents[3];OUT=APP/'database/dataset_integration'
sys.path.insert(0,str(APP/'database/stage01_consolidated_release/scripts'))
from stage1_common import connect,query,scalar,quote,sha,write,fingerprint,LIVE,PREFIX
from final_release_support import all_foreign_keys
CURRENT='CS09'

def csvrows(path):
 with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def insert(c,table,value):
 with c.cursor() as q:
  q.execute('INSERT INTO '+quote(table)+' ('+','.join(quote(k) for k in value)+') VALUES ('+','.join(['%s']*len(value))+')',tuple(value.values()));return q.lastrowid
def source(c,path):
 name=path.relative_to(APP).as_posix();h=sha(path);old=query(c,'SELECT source_file_id FROM sb_source_files WHERE source_file=%s AND source_sha256=%s',(name,h))
 id=old[0][0] if old else insert(c,'sb_source_files',{'source_file':name,'source_sha256':h,'source_kind':'CSV','observed_at':datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)})
 return {'source_file_id':id,'source_file':name,'source_sha256':h}
def batch(c,id,path,count,demo):
 kind='SYNTHETIC' if demo else 'SECONDARY' if id.endswith('secondary') else 'BANKING';readiness='DEMO ONLY' if demo else 'STAGING ONLY';layer='DEMO' if demo else 'STAGING'
 h=sha(path);old=query(c,'SELECT source_sha256 FROM sb_dataset_registry WHERE dataset_id=%s',(id,))
 if old and old[0][0]!=h:raise ValueError('Existing release content differs; preserve and review: '+id)
 if not old:insert(c,'sb_dataset_registry',{'dataset_id':id,'source_path':path.relative_to(APP).as_posix(),'source_sha256':h,'readiness_status':readiness,'data_class':kind,'expected_rows':count,'manifest_sha256':h})
 old=query(c,'SELECT batch_id,batch_status,records_accepted FROM sb_import_batches WHERE idempotency_key=%s',(id+':'+h[:32],))
 if old:
  if old[0][1]!='SUCCEEDED' or old[0][2]!=count:raise ValueError('Incomplete batch requires investigation')
  return old[0][0],True
 b=insert(c,'sb_import_batches',{'dataset_id':id,'readiness_status':readiness,'data_class':kind,'target_layer':layer,'batch_status':'RUNNING','idempotency_key':id+':'+h[:32]})
 return b,False
def finish(c,b,count):
 with c.cursor() as q:q.execute("UPDATE sb_import_batches SET batch_status='SUCCEEDED',records_accepted=%s WHERE batch_id=%s",(count,b))
def extract():
 path=APP/'datasets/D_CustomerSatisfaction/CS09_PROVISIONAL_ACADEMIC_DEMO_RELEASE.zip';target=OUT/'current'
 with zipfile.ZipFile(path) as z:
  selected=[n for n in z.namelist() if n.startswith('CS09/datasets/') and n.endswith('.csv') or n in ['CS09/README.md','CS09/metadata/CS09_INTEGRATION_MANIFEST.csv','CS09/metadata/CS09_RELEASE_STATUS.json','CS09/policy/CS08_SCORING_POLICY.json']]
  for name in selected:
   p=target/name
   if not p.resolve().is_relative_to(target.resolve()):raise ValueError('Unsafe archive path')
   raw=z.read(name)
   if p.exists() and p.read_bytes()!=raw:raise ValueError('Preserve differing extracted file: '+name)
   p.parent.mkdir(parents=True,exist_ok=True)
   if not p.exists():p.write_bytes(raw)
  for row in csvrows(target/'CS09/metadata/CS09_INTEGRATION_MANIFEST.csv'):
   p=target/'CS09'/row['path']
   if p.exists() and sha(p)!=row['sha256']:raise ValueError('CS09 manifest checksum mismatch')
 return target/'CS09'
SERVICE_MAP={'Savings accounts':'SVC_SAVINGS','Checking accounts':'SVC_CHECKING','Time deposits':'SVC_TIME_DEPOSIT','Personal loans':'SVC_PERSONAL_LOAN','Business loans':'SVC_BUSINESS_LOAN','Housing loans':'SVC_HOUSING_LOAN','Auto loans':'SVC_AUTO_LOAN','Credit cards':'SVC_CREDIT_CARD','Debit cards':'SVC_DEBIT_CARD','Mobile banking':'SVC_MOBILE_BANKING','Online banking':'SVC_ONLINE_BANKING','Digital banking':'SVC_DIGITAL_BANKING','Remittance':'SVC_REMITTANCE','Microfinance':'SVC_MICROFINANCE'}
def services(value):
 tokens=[v.strip() for v in (value or '').split(';') if v.strip()]
 return [SERVICE_MAP[v] for v in tokens if v in SERVICE_MAP],[v for v in tokens if v not in SERVICE_MAP and v!='None (no current account)']
DEFINITIONS={'service_quality':(['reliability','responsiveness','convenience','accessibility'],3),'trust_security':(['trust','privacy','perceived_security'],2),'digital_banking':(['ease_of_use','digital_reliability','app_experience'],2),'loyalty':(['recommend','retention_intention'],2),'overall_satisfaction':(['overall_satisfaction'],1)}
def scores(row):
 result={}
 for key,(items,minimum) in DEFINITIONS.items():
  valid=[Decimal(row[i]) for i in items if row.get(i)]
  if any(not Decimal(1)<=v<=5 for v in valid):raise ValueError('Rating out of range')
  result[key]=sum(valid)/len(valid) if len(valid)>=minimum else None
 core=row['client_status']=='Existing' and all(result[k] is not None for k in ['service_quality','trust_security','loyalty','overall_satisfaction'])
 if not core:result={k:None for k in result}
 if row.get('digital_banking_user')!='Yes':result['digital_banking']=None
 return result,core
def stage(c,id,path,rows,entity,typed=None):
 b,reused=batch(c,id,path,len(rows),False)
 if reused:return {'reused':len(rows),'inserted':0}
 src=source(c,path)
 for no,row in enumerate(rows,2):
  key=row.get('branch_id') or row.get('bank_id') or row.get('record_id')
  sid=insert(c,'sb_stage_records',{'batch_id':b,'dataset_id':id,'target_layer':'STAGING','data_class':'SECONDARY' if id.endswith('secondary') else 'BANKING','entity_type':entity,**src,'source_row':no,'record_key':key,'raw_payload':json.dumps(row,ensure_ascii=False),'verification_status':'CORROBORATED','mapping_status':'EXACT_MATCH' if row.get('bank_id') else 'NOT_APPLICABLE'})
  if typed:typed(c,sid,row)
 finish(c,b,len(rows));return {'reused':0,'inserted':len(rows)}
def integrate(c,apply=False):
 name=scalar(c,'SELECT DATABASE()')
 if name!=LIVE and not re.fullmatch(PREFIX+r'[0-9a-f]{32}',name):raise PermissionError('Unexpected database')
 c.rollback()
 if scalar(c,"SELECT GET_LOCK('satisbank_sp9_import',5)")!=1:raise RuntimeError('Import lock unavailable')
 try:
  c.rollback();c.start_transaction();before=fingerprint(c)
  banks=dict(query(c,'SELECT bank_id,official_name FROM sb_bank_identities'));locs={n:id for id,n in query(c,'SELECT lgu_id,locality_name FROM sb_localities')}
  assert len(banks)==49 and len(locs)==48
  folder=extract();masterpath=APP/'datasets/B_Bank master & scope/bank_master.csv';master=csvrows(masterpath);localities=csvrows(APP/'datasets/B_Bank master & scope/localities.csv')
  assert len(master)==49 and len(localities)==48 and all(banks.get(r['bank_id'])==r['bank_name'] for r in master) and all(locs.get(r['locality_name'])==r['lgu_id'] for r in localities)
  counts={};counts['bank_master']=stage(c,'B-master-v1',masterpath,master,'BANK',lambda c,id,r:insert(c,'sb_stage_bank_evidence',{'stage_id':id,'bank_id':r['bank_id'],'source_operating_status':r['status_label'],'source_classification':r['bank_type'],'raw_official_name':r['bank_name']}))
  counts['localities']={'reused':48,'inserted':0}
  path=APP/'datasets/C_Branches & maps/nearby_banks.csv';branches=csvrows(path)
  assert len(branches)==109 and len({r['branch_id'] for r in branches})==109 and sum(r['demo_pin']=='1' for r in branches)==50
  for r in branches:
   assert r['bank_id'] in banks and r['municipality'] in locs
   if r['demo_pin']=='1':assert r['latitude'] and r['longitude'] and -90<=Decimal(r['latitude'])<=90 and -180<=Decimal(r['longitude'])<=180
   else:assert not r['latitude'] and not r['longitude']
  counts['branches']=stage(c,'BM05-branches',path,branches,'BRANCH',lambda c,id,r:insert(c,'sb_stage_branch_candidates',{'stage_id':id,'candidate_id':'BM05:'+r['branch_id'],'bank_id':r['bank_id'],'lgu_id':locs[r['municipality']],'branch_name':r['branch_name'],'street_address':r['address'],'latitude':r['latitude'] or None,'longitude':r['longitude'] or None,'facility_type':'BRANCH','locator_status':'CORROBORATED','coordinate_status':'UNVERIFIED' if r['demo_pin']=='1' else 'MISSING','opening_hours_raw':r['operating_hours'] or None}))
  unresolved={};survey=csvrows(folder/'datasets/demo/synthetic_customer_survey_responses.csv');source_metrics={r['respondent_id']:r for r in csvrows(folder/'datasets/demo/customer_satisfaction_metrics.csv')}
  assert len(survey)==500 and len({r['respondent_id'] for r in survey})==500
  metricrows=[];prepared=[]
  for raw in survey:
   assert banks.get(raw['bank_id'])==raw['bank_name'] and raw['city_municipality'] in locs
   row={k:(v or None) for k,v in raw.items()};metrics,core=scores(raw)
   row['_canonical_lgu_id']=locs[raw['city_municipality']];row['_cs08_eligible']=core;row['_cs08_scores']={k:str(v) if v is not None else None for k,v in metrics.items()}
   used,unknown=services(raw['banking_services_used']);preferred,unknown2=services(raw['preferred_banking_services'] or raw['preferred_banking_service'])
   row['_canonical_used_services']=used;row['_canonical_preferred_services']=preferred;row['_unresolved_services']=unknown+unknown2
   for item in unknown+unknown2:unresolved[item]=unresolved.get(item,0)+1
   for key,col in [('service_quality','service_quality_score'),('trust_security','trust_and_security_score'),('digital_banking','digital_banking_score'),('loyalty','customer_loyalty_score'),('overall_satisfaction','overall_satisfaction_score')]:
    published=source_metrics[raw['respondent_id']][col]
    if metrics[key] is not None and published:assert abs(metrics[key]-Decimal(published))<Decimal('0.000001')
   prepared.append(row);metricrows.append(metrics)
  for key,path,table in [('survey',folder/'datasets/demo/synthetic_customer_survey_responses.csv','sb_demo_responses'),('metrics',folder/'datasets/demo/customer_satisfaction_metrics.csv','sb_demo_metrics')]:
   b,reused=batch(c,'CS09-'+key,path,500,True)
   if not reused:
    src=source(c,path)
    for no,(row,metrics) in enumerate(zip(prepared,metricrows),2):
     value={'respondent_id':'CS09:'+row['respondent_id'],'batch_id':b,**src,'source_row':no,'raw_payload':json.dumps(row,ensure_ascii=False)}
     value.update({'bank_id':row['bank_id']} if key=='survey' else {k:metrics[k] for k in ['service_quality','trust_security','digital_banking','loyalty']});insert(c,table,value)
    finish(c,b,500)
   counts[key]={'inserted':0 if reused else 500,'reused':500 if reused else 0}
  path=folder/'datasets/demo/customer_reviews_synthetic.csv';reviews=csvrows(path);assert len(reviews)==392 and len({r['review_id'] for r in reviews})==392
  b,reused=batch(c,'CS09-reviews',path,392,True)
  if not reused:
   src=source(c,path)
   for no,row in enumerate(reviews,2):
    assert banks.get(row['bank_id'])==row['bank_name'] and row['sentiment'] in ['Positive','Neutral','Negative']
    row={k:(v or None) for k,v in row.items()};insert(c,'sb_demo_reviews',{'review_id':'CS09:'+row['review_id'],'bank_id':row['bank_id'],'batch_id':b,**src,'source_row':no,'rating':int(row['rating']) if row['rating'] else None,'review_text':row['review_text'],'raw_payload':json.dumps(row,ensure_ascii=False)})
   finish(c,b,392)
  counts['reviews']={'inserted':0 if reused else 392,'reused':392 if reused else 0}
  path=folder/'datasets/secondary/bsp_secondary_data.csv';secondary=csvrows(path);assert len(secondary)==81
  counts['secondary']=stage(c,'CS09-secondary',path,secondary,'OTHER')
  # observed_at describes this actual file revalidation, never an invented publication/review date.
  # Repair only zero dates on this import's six source registrations; historical entries are untouched.
  ids=['B-master-v1','BM05-branches','CS09-survey','CS09-metrics','CS09-reviews','CS09-secondary']
  for sfid,observed in query(c,'SELECT f.source_file_id,f.observed_at FROM sb_source_files f JOIN sb_dataset_registry d ON d.source_path=f.source_file AND d.source_sha256=f.source_sha256 WHERE d.dataset_id IN ('+','.join(['%s']*len(ids))+')',tuple(ids)):
   if observed is None:
    with c.cursor() as q:q.execute('UPDATE sb_source_files SET observed_at=UTC_TIMESTAMP() WHERE source_file_id=%s',(sfid,))
  for table,id,expected in [('sb_stage_records','B-master-v1',49),('sb_stage_records','BM05-branches',109),('sb_stage_records','CS09-secondary',81),('sb_demo_responses','CS09-survey',500),('sb_demo_metrics','CS09-metrics',500),('sb_demo_reviews','CS09-reviews',392)]:
   assert scalar(c,'SELECT COUNT(*) FROM '+quote(table)+' r JOIN sb_import_batches b ON b.batch_id=r.batch_id WHERE b.dataset_id=%s',(id,))==expected,'Release row count differs: '+id
  after=fingerprint(c)
  for table in ['users','user_preferences','sb_saved_banks','sb_saved_comparisons','sb_bank_identities','sb_localities','sb_service_categories','sb_operational_banks','sb_operational_profiles','sb_operational_services','sb_operational_products','sb_operational_rates','sb_operational_fees']:
   assert after[table]==before[table],table+' preservation failed'
  assert all(before[n]['schema_sha256']==after[n]['schema_sha256'] for n in before)
  fks=all_foreign_keys(c)
  result={'applied':apply,'datasets':counts,'unresolved_service_occurrences':unresolved,'active_demo_respondents':500,'existing':sum(r['client_status']=='Existing' for r in survey),'prospective':sum(r['client_status']=='Prospective' for r in survey),'eligible_existing':sum(row['_cs08_eligible'] for row in prepared),'map_pins':50,'address_only':59,'foreign_keys_checked':len(fks),'stage1_operational_banks':after['sb_operational_banks']['records'],'counts':{n:info['records'] for n,info in after.items()},'protected_records_unchanged':True,'schema_changed':False}
  if apply:c.commit()
  else:c.rollback()
  return result
 except Exception:c.rollback();raise
 finally:query(c,"SELECT RELEASE_LOCK('satisbank_sp9_import')")
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--apply',action='store_true');args=parser.parse_args()
 with connect() as c:result=integrate(c,args.apply)
 write(OUT/('IMPORT_RESULT.json' if args.apply else 'DRY_RUN_RESULT.json'),result)
 print(json.dumps(result))
