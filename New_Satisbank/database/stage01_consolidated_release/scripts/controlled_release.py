"""Stage1 review validator, subset planner and isolated-only release/rollback writer.
Live execution is intentionally unavailable until genuine record decisions and final deployment approval.
"""
import collections,datetime,json,re
from decimal import Decimal
from pathlib import Path
from openpyxl import load_workbook
from stage1_common import *
from build_approval_package import row
ORDER={'RATE_DATE':0,'MAPPING':0,'CLASSIFICATION':1,'BANK':2,'PROFILE':3,'PRODUCT':4,'SERVICE':5,'RATE':6}
PK={'sb_bank_identities':['bank_id'],'sb_stage_products':['stage_id'],'sb_sp_product_versions':['stage_id'],'sb_source_files':['source_file_id'],'sb_source_evidence':['evidence_id'],
 'sb_operational_banks':['bank_id'],'sb_operational_profiles':['bank_id'],'sb_operational_products':['product_id'],'sb_operational_services':['bank_id','service_id'],'sb_operational_rates':['rate_id']}
SCOPES={'BANK':'CURRENT_BANK_OPERATION','PROFILE':'PROFILE_INFORMATION','PRODUCT':'PRODUCT_TERMS','SERVICE':'SERVICE_AVAILABILITY','RATE':'RATE_TERMS'}
EDITABLE={'Review Decision','Reviewer Identity','Actual Verification Date','Approved Valid Until','Reviewer Remarks'}
def package():
 p=read(OUT/'PROPOSED_RELEASE_MANIFEST.json');expected=p.pop('package_sha256')
 if jhash(p)!=expected:raise RuntimeError('Proposal package changed')
 p['package_sha256']=expected
 if sha(OUT/p['review_records_file'])!=p['review_records_sha256']:raise RuntimeError('Approval review record set changed')
 for n in p['nodes']:
  if jhash({k:v for k,v in n.items() if k!='sha256'})!=n['sha256']:raise RuntimeError('Record proposal changed')
 for f,h in p['source_inputs'].items():
  if sha(APP/f)!=h:raise RuntimeError('Accepted source input changed')
 for n in p['nodes']:
  for f,h in n['sources'].items():
   if sha(APP/f)!=h:raise RuntimeError('Source archive changed')
 return p
def day(v):
 if isinstance(v,datetime.datetime):return v.date()
 if isinstance(v,datetime.date):return v
 try:return datetime.date.fromisoformat(v) if isinstance(v,str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}',v) else None
 except ValueError:return None
def valid_decision(n,d,today,test=False):
 if d.get('Review Decision')!='Approve':return False
 if not n['eligible']:raise ValueError('Unsupported scope cannot be approved: '+n['id'])
 reviewer=d.get('Reviewer Identity')
 if not isinstance(reviewer,str) or not reviewer.strip() or len(reviewer)>255:raise ValueError('Actual reviewer required: '+n['id'])
 if not test and re.search(r'ISOLATED|FIXTURE|CHATGPT|CODEX',reviewer,re.I):raise ValueError('Test/agent identity is not a genuine reviewer')
 verified=day(d.get('Actual Verification Date'))
 if not verified or verified>today:raise ValueError('Actual completed review date required: '+n['id'])
 if n['kind'] in SCOPES:
  until=day(d.get('Approved Valid Until'))
  if not until or not verified<=today<=until:raise ValueError('Approved current validity horizon required: '+n['id'])
 if n['kind']=='RATE':
  p=n['payload'];effective=day(p.get('Supported Effective Date'));expiry=day(p.get('Supported Expiration Date'))
  if not p.get('Financial Release Fields Supported') or not effective or effective>today or (expiry and expiry<today):raise ValueError('Financial term prerequisites missing')
 return True
def load_decisions(path,today):
 p=package();w=load_workbook(path,read_only=True,data_only=False)
 if w['Instructions'].cell(2,2).value!=p['package_sha256']:raise ValueError('Workbook belongs to a different package')
 sheet=w['Record Decisions'];it=sheet.iter_rows();head=[c.value for c in next(it)];nodes={n['id']:n for n in read(OUT/p['review_records_file'])};seen=set();decisions={}
 for cells in it:
  if any(c.data_type=='f' for c in cells):raise ValueError('Review formulas are not allowed')
  values=dict(zip(head,[c.value for c in cells]));id=values.get('Decision ID')
  if id in seen or id not in nodes:raise ValueError('Unknown or duplicated record decision')
  seen.add(id);expected=row(nodes[id])
  if any(values.get(k)!=v for k,v in expected.items() if k not in EDITABLE):raise ValueError('Immutable review fields edited: '+id)
  state=values.get('Review Decision')
  if state not in {None,'','Pending','Approve','Reject'}:raise ValueError('Invalid review decision')
  if state=='Approve':valid_decision(nodes[id],values,today)
  decisions[id]={k:values.get(k) for k in EDITABLE}
 w.close()
 if seen!=set(nodes):raise ValueError('Review records omitted')
 return decisions
def plan(decisions,today,test=False):
 p=package();approved={}
 for n in read(OUT/p['review_records_file']):
  if valid_decision(n,decisions.get(n['id'],{}),today,test):approved[n['id']]=n
 active={};blocked=[];byprod={};banks={};maps={};date_approved=False
 for n in sorted(approved.values(),key=lambda n:(ORDER[n['kind']],n['id'])):
  kind=n['kind'];v=n['payload'];reason=None
  if kind=='RATE_DATE':date_approved=True
  if kind=='BANK':banks[v['Bank ID']]=n['id']
  elif kind=='MAPPING':maps[v['Product ID']]=n['id']
  elif kind in SCOPES and v['Bank ID'] not in banks:reason='Operating-bank approval missing'
  if not reason and kind=='PRODUCT':
   if v.get('Category Mapping Approval Required') and v['Product ID'] not in maps:reason='Category mapping approval missing'
   else:byprod[v['Product ID']]=n['id']
  if not reason and kind=='SERVICE' and not any(pid in byprod for pid in v['Supporting Product IDs']):reason='No approved supporting product dependency'
  if not reason and kind=='RATE' and v['Product ID'] not in byprod:reason='Approved product parent missing'
  if not reason and kind=='RATE' and v.get('Record ID')=='REC6-7A16C98A3AEA7FB7' and not date_approved:reason='Separate Maya effective-date correction approval missing'
  if reason:blocked.append({'id':n['id'],'reason':reason})
  else:active[n['id']]=n
 return {'package_sha256':p['package_sha256'],'nodes':list(active.values()),'blocked':blocked,'counts':dict(collections.Counter(n['kind'] for n in active.values())),'decision_sha256':jhash(decisions)}
def get(c,table,key):
 if table not in PK:raise ValueError('Unknown release table')
 with c.cursor(dictionary=True) as q:
  q.execute('SELECT * FROM '+quote(table)+' WHERE '+' AND '.join(quote(k)+'=%s' for k in PK[table]),tuple(key[k] for k in PK[table]));return q.fetchone()
def canonical(v):return json.loads(json.dumps(v,sort_keys=True,default=str))
def equal(a,b):return canonical(a)==canonical(b)
def own_insert(c,ledger,table,values):
 if table not in PK:raise ValueError('Unknown insert target')
 with c.cursor() as q:
  cols=list(values);q.execute('INSERT INTO '+quote(table)+' ('+','.join(quote(k) for k in cols)+') VALUES('+','.join(['%s']*len(cols))+')',tuple(values[k] for k in cols))
  key={k:values.get(k,q.lastrowid) for k in PK[table]}
 after=get(c,table,key);ledger['ops'].append({'table':table,'key':key,'before':None,'after':after});return key
def own_update(c,ledger,table,key,values,expected=None):
 before=get(c,table,key)
 if before is None or (expected is not None and any(not equal(before.get(k),v) for k,v in expected.items())):raise RuntimeError('Reviewed preimage mismatch: '+table)
 if all(equal(before.get(k),v) for k,v in values.items()):return
 with c.cursor() as q:q.execute('UPDATE '+quote(table)+' SET '+','.join(quote(k)+'=%s' for k in values)+' WHERE '+' AND '.join(quote(k)+'=%s' for k in PK[table]),tuple(values.values())+tuple(key[k] for k in PK[table]))
 ledger['ops'].append({'table':table,'key':key,'before':before,'after':get(c,table,key)})
def check_owned(c,ledger):
 seen=set()
 for op in reversed(ledger['ops']):
  key=(op['table'],jhash(op['key']))
  if key in seen:continue
  seen.add(key)
  if not equal(get(c,op['table'],op['key']),op['after']):raise RuntimeError('Release-owned row changed; safe replay/rollback refused')
def apply(c,decisions,today,prior=None,inject_after=None):
 # Guard is before every mutation; no live target is accepted by this reviewed preparation writer.
 test_guard(c);proposal=plan(decisions,today,test=True)
 if prior:
  if prior['package_sha256']!=proposal['package_sha256'] or prior['decision_sha256']!=proposal['decision_sha256']:raise RuntimeError('Replay decision/package mismatch')
  check_owned(c,prior);return {'status':'ALREADY_APPLIED','ledger':prior,'counts':proposal['counts']}
 c.rollback()
 if scalar(c,"SELECT GET_LOCK('satisbank_stage1_release',5)")!=1:raise RuntimeError('Release lock unavailable')
 ledger={'status':'ISOLATED_REHEARSAL_ONLY','package_sha256':proposal['package_sha256'],'decision_sha256':proposal['decision_sha256'],'decisions':decisions,'ops':[]}
 sourceids={};applied=0
 def evidence(n):
  p=n['payload'];url=p.get('Official Source URL');file=p.get('Archive File');checksum=p.get('Archive SHA256')
  if not file or n['sources'].get(file)!=checksum:raise RuntimeError('Primary evidence archive is not pinned')
  sk=(file,checksum)
  if sk not in sourceids:
   rows=query(c,'SELECT source_file_id FROM sb_source_files WHERE source_file=%s AND source_sha256=%s',(file,checksum))
   if len(rows)>1:raise RuntimeError('Ambiguous source-file registry match')
   if rows:sourceids[sk]=rows[0][0]
   else:sourceids[sk]=own_insert(c,ledger,'sb_source_files',{'source_file':file,'source_sha256':checksum,'source_kind':'DOCUMENT'})['source_file_id']
  d=decisions[n['id']]
  value={'source_file_id':sourceids[sk],'source_url':url,'subject_bank_id':p['Bank ID'],'evidence_scope':SCOPES[n['kind']],'verification_status':'VERIFIED',
   'evidence_summary':json.dumps({'review_record':n['id'],'proposal_sha256':n['sha256'],'isolated_rehearsal':True,'approved_claim':n['changes'],'source_archives':n['sources'],'remarks':d.get('Reviewer Remarks')},ensure_ascii=False,default=str),
   'reviewed_by':d['Reviewer Identity'],'verified_on':day(d['Actual Verification Date']),'valid_until':day(d['Approved Valid Until'])}
  return own_insert(c,ledger,'sb_source_evidence',value)['evidence_id']
 try:
  c.start_transaction()
  for n in proposal['nodes']:
   kind=n['kind'];p=n['payload'];bid=p['Bank ID'];d=decisions[n['id']]
   dates={'verified_on':day(d['Actual Verification Date']),'valid_until':day(d['Approved Valid Until'])} if kind in SCOPES else {}
   if kind=='MAPPING':
    pid=p['Product ID'];target=p['Proposed Category ID']
    rows=query(c,'SELECT stage_id FROM sb_stage_products WHERE product_id=%s',(pid,))
    if len(rows)!=1:raise RuntimeError('Product identity ambiguous')
    own_update(c,ledger,'sb_stage_products',{'stage_id':rows[0][0]},{'service_id':target},{'service_id':p['Existing Canonical Product Service ID']})
    rows=query(c,'SELECT stage_id FROM sb_sp_product_versions WHERE product_id=%s',(pid,))
    if len(rows)!=1:raise RuntimeError('Publication version ambiguous')
    own_update(c,ledger,'sb_sp_product_versions',{'stage_id':rows[0][0]},{'service_id':target},{'service_id':p['Existing Publication Service ID']})
   elif kind=='CLASSIFICATION':
    own_update(c,ledger,'sb_bank_identities',{'bank_id':bid},{'bank_classification':p['Proposed Classification']},{'bank_classification':p['Existing Classification']})
   elif kind=='BANK':
    own_update(c,ledger,'sb_bank_identities',{'bank_id':bid},{'current_operating_status':'CONFIRMED_ACTIVE'},{'current_operating_status':'UNKNOWN'})
    own_insert(c,ledger,'sb_operational_banks',{'bank_id':bid,**dates,'evidence_id':evidence(n)})
   elif kind=='PROFILE':
    own_insert(c,ledger,'sb_operational_profiles',{'bank_id':bid,'stage_id':p['Source Stage ID'],'profile_json':json.dumps(p['Proposed Profile JSON'],ensure_ascii=False),'evidence_id':evidence(n)})
   elif kind=='PRODUCT':
    native=get(c,'sb_stage_products',{'stage_id':p['Source Stage ID']})
    publication=query(c,'SELECT bank_id,service_id FROM sb_sp_product_versions WHERE product_id=%s',(p['Product ID'],))
    category_ok=bool(native and (native['service_id']==p['Service Category ID'] or (native['service_id'] is None and len(publication)==1 and publication[0]==(bid,p['Service Category ID']))))
    if not native or native['bank_id']!=bid or native['product_id']!=p['Product ID'] or not category_ok:raise RuntimeError('Product ownership/category differs from approved graph')
    own_insert(c,ledger,'sb_operational_products',{'product_id':p['Product ID'],'bank_id':bid,'stage_id':p['Source Stage ID'],'product_name':p['Official Product Name'],'service_id':p['Service Category ID'],**dates,'evidence_id':evidence(n)})
   elif kind=='SERVICE':
    own_insert(c,ledger,'sb_operational_services',{'bank_id':bid,'service_id':p['Service ID'],'stage_id':p['Source Stage ID'],'availability':'Available',**dates,'evidence_id':evidence(n)})
   elif kind=='RATE':
    product=next(x['payload'] for x in proposal['nodes'] if x['kind']=='PRODUCT' and x['payload']['Product ID']==p['Product ID'])
    own_insert(c,ledger,'sb_operational_rates',{'rate_id':p['Record ID'],'bank_id':bid,'product_id':p['Product ID'],'service_id':product['Service Category ID'],'stage_id':p['Source Stage ID'],'scope_type':'PRODUCT','currency':p['Currency'],'disclosure_status':'NUMERIC','conditions_raw':p['Conditions'],
     'effective_date':p['Supported Effective Date'],'expiration_date':p.get('Supported Expiration Date'),**dates,'evidence_id':evidence(n),'published_rate_raw':p['Published Terms'],'rate_period':p['Rate Period'],'rate_unit':'PERCENTAGE_POINTS','annual_rate':p['Value'],'tier_raw':p['Amount Or Balance Tier'] if isinstance(p['Amount Or Balance Tier'],str) else json.dumps(p['Amount Or Balance Tier'],sort_keys=True)})
   applied+=1
   if inject_after is not None and applied>=inject_after:raise RuntimeError('Injected isolated failure')
  c.commit();ledger['counts']=proposal['counts'];return {'status':'ISOLATED_APPLIED','ledger':ledger,'counts':proposal['counts']}
 except Exception:c.rollback();raise
 finally:query(c,"SELECT RELEASE_LOCK('satisbank_stage1_release')")
def rollback(c,ledger):
 test_guard(c);c.rollback()
 if scalar(c,"SELECT GET_LOCK('satisbank_stage1_release',5)")!=1:raise RuntimeError('Release lock unavailable')
 try:
  c.start_transaction();check_owned(c,ledger)
  for op in reversed(ledger['ops']):
   table=op['table'];key=op['key']
   if op['before'] is None:
    with c.cursor() as q:q.execute('DELETE FROM '+quote(table)+' WHERE '+' AND '.join(quote(k)+'=%s' for k in PK[table]),tuple(key[k] for k in PK[table]))
   else:
    values={k:v for k,v in op['before'].items() if k not in PK[table]}
    with c.cursor() as q:q.execute('UPDATE '+quote(table)+' SET '+','.join(quote(k)+'=%s' for k in values)+' WHERE '+' AND '.join(quote(k)+'=%s' for k in PK[table]),tuple(values.values())+tuple(key[k] for k in PK[table]))
  c.commit()
 except Exception:c.rollback();raise
 finally:query(c,"SELECT RELEASE_LOCK('satisbank_stage1_release')")
def protect_ledger(ledger):
 PRIVATE.mkdir(parents=True,exist_ok=True);path=PRIVATE/('isolated_rehearsal_ledger_'+uuid4().hex+'.dpapi')
 raw=json.dumps(ledger,default=str,ensure_ascii=False).encode();encrypted=crypt(zlib.compress(raw))
 if crypt(encrypted,True)!=zlib.compress(raw):raise RuntimeError('Protected ledger verification failed')
 with path.open('xb') as f:f.write(encrypted)
 return {'protected_path':path.relative_to(APP).as_posix(),'sha256':sha(path),'scope':'ISOLATED REHEARSAL ONLY; not live approval or live release ledger'}
def main():
 today=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).date()
 decisions=load_decisions(OUT/'CONSOLIDATED_APPROVAL_REVIEW.xlsx',today);p=plan(decisions,today)
 report={'genuine_approved_records':sum(d.get('Review Decision')=='Approve' for d in decisions.values()),'approved_connected_counts':p['counts'],'blocked_approved_records':p['blocked'],'package_sha256':p['package_sha256'],'actual_live_release':False,'deployment_permission':False}
 write(OUT/'validation/ACTUAL_REVIEW_STATUS.json',report);print(json.dumps(report))
if __name__=='__main__':main()
