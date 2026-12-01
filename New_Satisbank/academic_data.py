"""Explicit local demonstration adapters; never label synthetic/published data VERIFIED."""
from collections import Counter,defaultdict
from decimal import Decimal
from fractions import Fraction
import json
from flask import current_app,has_app_context,g

LABEL='Academic Demonstration — Simulated Customer Satisfaction Data'
def enabled():return has_app_context() and current_app.config.get('ACADEMIC_DEMO_MODE',False)
def query(c,sql,args=()):
 with c.cursor(dictionary=True) as q:q.execute(sql,args);return q.fetchall()
def payloads(c,dataset):
 return [json.loads(r['raw_payload']) for r in query(c,'SELECT raw_payload FROM sb_stage_records WHERE dataset_id=%s ORDER BY source_row',(dataset,))]
def responses(c):
 return [dict(json.loads(r['raw_payload']),_record_id=r['respondent_id']) for r in query(c,"SELECT r.respondent_id,r.raw_payload FROM sb_demo_responses r JOIN sb_import_batches b USING(batch_id) WHERE b.dataset_id='CS09-survey' AND r.data_class='SYNTHETIC' AND r.data_label='DEMO ONLY' ORDER BY r.respondent_id")]
def reviews(c,bank=None):
 return [dict(json.loads(r['raw_payload']),_record_id=r['review_id']) for r in query(c,"SELECT r.review_id,r.raw_payload FROM sb_demo_reviews r JOIN sb_import_batches b USING(batch_id) WHERE b.dataset_id='CS09-reviews' AND r.data_label='DEMO ONLY'"+(' AND r.bank_id=%s' if bank else '')+' ORDER BY r.review_id',(bank,) if bank else ())]
def banks(c):
 return [dict(r,data_origin='SOURCE_REPORTED_BANK_IDENTITY',data_label='ACADEMIC DEMO',source_url=None,evidence_status='NOT_OPERATIONALLY_VERIFIED') for r in query(c,'SELECT * FROM sb_bank_identities ORDER BY bank_id')]
def branch_directory(c):
 locs={r['locality_name']:r['lgu_id'] for r in query(c,'SELECT lgu_id,locality_name FROM sb_localities')}
 return [dict(r,locality_id=locs.get(r['municipality']),locality=r['municipality'],demo_pin=r['demo_pin']=='1',latitude=float(r['latitude']) if r.get('latitude') else None,longitude=float(r['longitude']) if r.get('longitude') else None,data_origin='BM05_APPROXIMATE_DEMO',data_label='ACADEMIC DEMO') for r in payloads(c,'BM05-branches')]
def profiles(c):return {r['bank_id']:r for r in payloads(c,'B-master-v1')}
def published_products(c,bank=None,service=None):
 # Prepared Stage1 product identities are reused as source-supported publication scope only.
 # This does not release their pending operational records or financial values.
 from pathlib import Path
 p=Path(__file__).resolve().parent/'database/stage01_consolidated_release/final_review/FINAL_APPROVED_RELEASE_MANIFEST.json'
 if not p.exists():return []
 approved={n['payload']['Product ID'] for n in json.loads(p.read_text('utf-8'))['nodes'] if n['kind']=='PRODUCT'}
 result=[]
 for row in query(c,"SELECT v.product_id,v.bank_id,v.service_id,v.stage_id,v.official_product_name AS product_name,s.raw_payload,e.source_url,c.service_name FROM sb_sp_product_versions v JOIN sb_stage_records s USING(stage_id) LEFT JOIN sb_source_evidence e ON e.evidence_id=s.source_evidence_id LEFT JOIN sb_service_categories c ON c.service_id=v.service_id ORDER BY v.product_id"):
  if row['product_id'] not in approved or (bank and row['bank_id']!=bank) or (service and row['service_id']!=service):continue
  raw=json.loads(row.pop('raw_payload'));url=row.pop('source_url') or raw.get('Source_URL') or raw.get('Official_Source_URL') or raw.get('Official Source URL') or raw.get('source_url')
  # Some already reviewed category links remain NULL pending Stage1; no mapping is inferred here.
  if not row['service_id']:continue
  result.append(dict(row,source_url=url,data_origin='SUPPORTED_PUBLISHED_PRODUCT',data_label='PUBLISHED — NOT OPERATIONALLY VERIFIED',evidence_status='CORROBORATED'))
 return result
def services(c,bank=None,service=None):
 categories={r['service_id']:r['service_name'] for r in query(c,'SELECT service_id,service_name FROM sb_service_categories')}
 bykey={}
 for r in published_products(c,bank,service):
  key=(r['bank_id'],r['service_id']);bykey[key]=dict(bank_id=r['bank_id'],service_id=r['service_id'],service_name=categories.get(r['service_id']),availability='Available',source_url=r['source_url'],data_origin='SUPPORTED_PUBLISHED_PRODUCT',data_label='PUBLISHED — NOT OPERATIONALLY VERIFIED',evidence_status='CORROBORATED')
 return list(bykey.values())
def published_rates(c,bank=None,service=None):
 from pathlib import Path
 root=Path(__file__).resolve().parent
 scope=json.loads((root/'database/stage01_consolidated_release/final_review/FINAL_APPROVED_RELEASE_MANIFEST.json').read_text('utf-8'))
 candidates={n['payload']['Record ID']:n['payload'] for n in scope['nodes'] if n['kind']=='RATE'}
 result=[]
 for row in query(c,'SELECT * FROM sb_stage_rates ORDER BY rate_id'):
  p=candidates.get(row['rate_id'])
  if not p or (bank and row['bank_id']!=bank):continue
  category=next((r['service_id'] for r in published_products(c,row['bank_id']) if r['product_id']==row['product_id']),None)
  if service and category!=service:continue
  if Decimal(str(row['annual_rate']))!=Decimal(p['Value']):continue
  row.update(service_id=category,source_url=p['Official Source URL'],conditions_raw=p['Conditions'],tier_raw=p['Amount Or Balance Tier'],published_rate_raw=p['Published Terms'],data_label='PUBLISHED — NOT OPERATIONALLY VERIFIED',publication_status='Published schedule effective '+p['Supported Effective Date']+'; current offer/eligibility must be checked with the bank',evidence_status='CORROBORATED',data_origin='SUPPORTED_PUBLISHED_RATE',source_access_date=p['Source Access UTC'][:10])
  conditions=json.loads(p['Conditions']);row['display_conditions']=conditions['Conditions']+' '+conditions['Bonus_Eligibility'];row['display_tier']=json.loads(p['Amount Or Balance Tier'])['Tenor']
  result.append(row)
 return result
def measurements(c):
 cachekey='_cs09_'+str(id(c))
 if has_app_context() and hasattr(g,cachekey):return getattr(g,cachekey)
 grouped=defaultdict(list)
 for row in responses(c):
  if row.get('client_status')!='Existing' or not row.get('_cs08_eligible'):continue
  for key,value in row['_cs08_scores'].items():
   if value is not None:grouped[row['bank_id'],key].append(Fraction(value))
 result=[]
 review_groups=defaultdict(list)
 for r in reviews(c):review_groups[r['bank_id']].append(r)
 for (bank,key),values in grouped.items():
  mean=sum(values)/len(values)
  result.append(dict(bank_id=bank,dimension=key,value=Decimal(mean.numerator)/Decimal(mean.denominator),scale_min=Decimal(1),scale_max=Decimal(5),sample_count=len(values),instrument='CS08-v1',population='CS09 eligible simulated existing clients',period='2026-11-28 simulated cohort',comparable=True,data_label='DEMO ONLY',data_origin='SYNTHETIC_DEMO',source_url=None,display_eligible=len(values)>=3,rank_eligible=len(values)>=5,exact_mean=str(mean)))
  if key=='overall_satisfaction':result[-1]['feedback_summary']=feedback(c,bank,review_groups[bank])
 if has_app_context():setattr(g,cachekey,result)
 return result
def summary(measurements,banks):
 from dashboard_data import DIMENSIONS
 identities={r['bank_id']:r for r in banks};cards=[];ratings=defaultdict(dict)
 for key,label,icon in DIMENSIONS:
  group=[r for r in measurements if r['bank_id'] in identities and r['dimension']==key and r.get('data_origin')=='SYNTHETIC_DEMO']
  if len(identities)==1:group=[r for r in group if r['display_eligible']]
  card=dict(key=key,label=label,icon=icon,value=None)
  if group:
   count=sum(r['sample_count'] for r in group);value=sum(r['value']*r['sample_count'] for r in group)/count
   card.update(value=value,low=Decimal(1),high=Decimal(5),count=count,percent=float((value-1)/4*100),context='CS08-v1 · CS09 synthetic existing clients · 2026-11-28',sources=[])
   for r in group:ratings[r['bank_id']][key]=r
  cards.append(card)
 ranked=[]
 for bid,metrics in ratings.items():
  if 'overall_satisfaction' in metrics and metrics['overall_satisfaction']['rank_eligible']:ranked.append(dict(identities[bid],metrics=metrics,overall=metrics['overall_satisfaction']['value'],_exact=Fraction(metrics['overall_satisfaction']['exact_mean'])))
 ranked.sort(key=lambda r:(-r['_exact'],r['bank_id']))
 for row in ranked:row['rank']=1+sum(r['_exact']>row['_exact'] for r in ranked)
 digital=[dict(identities[k],rating=v['digital_banking']) for k,v in ratings.items() if 'digital_banking' in v and v['digital_banking']['display_eligible']]
 digital.sort(key=lambda r:(-r['rating']['value'],r['bank_id']))
 insights=[dict(title='Eligible simulated customer responses',label='Existing clients meeting CS08-v1 core rules',value=cards[0]['value'],low=1,high=5,context=str(cards[0].get('count',0))+' eligible responses; prospective clients excluded')] if cards[0]['value'] is not None else []
 return dict(cards=cards,rankings=ranked[:10],top_banks=ranked[:5],digital=digital[:10],insights=insights)
def feedback(c,bank,records=None):
 records=reviews(c,bank) if records is None else records
 if not records:return None
 sentiment=Counter(r['sentiment'] for r in records)
 return dict(summary='Simulated feedback: '+', '.join(f'{sentiment[k]} {k.lower()}' for k in ['Positive','Neutral','Negative'])+'.',positive=[r['review_text'] for r in records if r['sentiment']=='Positive'][:2],concerns=[r['review_text'] for r in records if r['sentiment']=='Negative'][:2],count=len(records),source_url=None,context='CS09 synthetic reviews — not authentic customer feedback')
def secondary(c,year=None):
 result=[]
 for r in payloads(c,'CS09-secondary'):
  if year and str(r['reference_year'])!=str(year):continue
  try:value=Decimal(r['value'])
  except Exception:value=None
  result.append(dict(indicator_id=r['record_id'],publication=r['publication_title'],institution=r['institution'],indicator=r['indicator'],observation_year=int(r['reference_year']),value_numeric=value,value_raw=r['value'],unit=r['unit'],geography=r['geographic_coverage'],source_url=r['official_source_url'],reference_period=r['reference_period'],period_type=r['period_type'],geographic_level=r['geographic_level'],denominator=r['population_or_denominator'],verification_status=r['verification_status'],verified_on=r['verification_date'],valid_until=None))
 return result

def assess(criterion,bank,inputs):
 from recommendation_engine import number
 value=None;records=[];reason='Information unavailable for this demonstration criterion.';kind=criterion['kind']
 if kind=='performance':
  records=[r for r in inputs['satisfaction'] if r['bank_id']==bank and r['dimension']==criterion['dimension'] and r.get('data_origin')=='SYNTHETIC_DEMO' and r.get('display_eligible')]
  if len(records)==1:value=(number(records[0]['value'])-1)/4;reason='CS09 simulated existing-client measurement; not genuine customer research.'
 elif kind=='service':
  records=[r for r in inputs['services'] if r['bank_id']==bank and r['service_id']==criterion['service'] and r.get('data_origin')=='SUPPORTED_PUBLISHED_PRODUCT']
  if records:value=Decimal(1);reason='Source-supported published product category; current operational release remains separate.'
 elif kind=='access' and criterion['channel']=='branches':
  records=[r for r in inputs['branches'] if r['bank_id']==bank and r.get('data_origin')=='BM05_APPROXIMATE_DEMO']
  if records:value=Decimal(1);reason='BM05 source-listed branch address; approximate demonstration location, not confirmed current operation or proximity.'
 elif kind=='financial':reason='Unverified/pending financial disclosures are excluded from demonstration recommendation calculations.'
 state='unknown' if value is None else 'matched' if value==1 else 'confirmed_not_matched' if value==0 else 'partially_matched'
 return dict(**criterion,state=state,value=value,reason=reason,evidence=[{'source_url':r.get('source_url') or r.get('branch_source_url') or '', 'data_origin':r.get('data_origin'),'sample_count':r.get('sample_count')} for r in records])
