"""Genuine-review Stage 1 writer. Live execution requires a separate future deployment approval.

The SQL dispatcher is shared by rehearsal and live execution. No test approval mode exists.
"""
import argparse,collections,copy,datetime,hashlib,json,re
from pathlib import Path
from stage1_common import *
import controlled_release as prior
from final_release_support import *
from controlled_release import get,own_insert,own_update,day,SCOPES
EXPECTED={'BANK':34,'PROFILE':34,'PRODUCT':49,'SERVICE':31,'RATE':5,'MAPPING':40,'CLASSIFICATION':4}
HELD_PRODUCTS={'PRD-0281','PRD-0604','PRD-0004','PRD-0346','PRD-0352'}
MANIFEST=ROOT/'FINAL_APPROVED_RELEASE_MANIFEST.json'

def today():return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).date()

def decision(n):
 a=n['approval']
 return {'Review Decision':a['decision'],'Reviewer Identity':a['reviewer'],'Actual Verification Date':a['review_date'],'Approved Valid Until':a['valid_until'],'Reviewer Remarks':a['source']}

def validate_manifest(value=None,asof=None):
 value=read(MANIFEST) if value is None else value;asof=asof or today()
 if jhash({k:v for k,v in value.items() if k!='manifest_sha256'})!=value['manifest_sha256']:raise ValueError('Final manifest hash mismatch')
 original=prior.package()
 if value['original_reviewed_package_sha256']!=original['package_sha256']:raise ValueError('Original approval package mismatch')
 if value['final_deployment_approval'] is not False or value['schema_changes'] or value['live_writes_executed']:raise ValueError('Preparation is not deployment permission')
 if value['reviewer']!='Priencethom' or value['actual_completed_review_date']!='2026-11-29':raise ValueError('Owner-supplied review identity/date differ')
 if value['previously_unsupported_scopes_remain_pending']!=158:raise ValueError('Unsupported scopes changed')
 original_nodes={n['id']:n for n in original['nodes']};ids=set();products={};banks=set();mappings=set()
 counts=collections.Counter(n['kind'] for n in value['nodes'])
 if dict(counts)!=EXPECTED:raise ValueError('Final approved scope differs; renewed scope review required')
 for n in value['nodes']:
  if n['id'] in ids or n['id'] not in original_nodes:raise ValueError('Duplicate or unreviewed decision')
  ids.add(n['id']);a=n['approval'];p=n['payload'];kind=n['kind']
  if n['origin_node_sha256']!=original_nodes[n['id']]['sha256']:raise ValueError('Original record identity changed')
  if jhash({k:v for k,v in n.items() if k!='sha256'})!=n['sha256']:raise ValueError('Final record hash mismatch')
  if a['origin']!='GENUINE_OWNER_SCOPE_REVIEW' or a['record_specific_scope']!=n['id'] or a['final_deployment_permission'] is not False:raise ValueError('Non-genuine or wrong-scope decision')
  if a['reviewer']!=value['reviewer'] or a['review_date']!=value['actual_completed_review_date']:raise ValueError('Record review metadata mismatch')
  if not prior.valid_decision(n,decision(n),asof,test=False):raise ValueError('Actual approval missing')
  until=prior.day(a['valid_until'])
  if kind in prior.SCOPES:
   cap=prior.day(a['review_date'])+datetime.timedelta(days=7 if kind=='RATE' else 30)
   expiry=prior.day(p.get('Supported Expiration Date'))
   if expiry:cap=min(cap,expiry)
   if until is None or until>cap:raise ValueError('Owner-approved validity exceeded')
  elif until is not None:raise ValueError('Unapproved nonoperational validity interval')
  if kind=='RATE_DATE' or (kind=='RATE' and p['Bank ID']!='SB-047'):raise ValueError('Held Maya or other rate excluded')
  if kind=='PRODUCT':
   if p['Product ID'] in HELD_PRODUCTS:raise ValueError('Held product cannot be released')
   products[p['Product ID']]=p
  if kind=='BANK':banks.add(p['Bank ID'])
  if kind=='MAPPING':mappings.add(p['Product ID'])
  for file,checksum in n['sources'].items():
   path=(APP/file).resolve()
   if not path.is_relative_to(APP.resolve()) or sha(path)!=checksum:raise ValueError('Approved evidence checksum mismatch')
  if kind=='PRODUCT' and p['Bank ID']=='SB-023':
   for key in ['Eligibility Requirements','Application Requirements']:
    if not p.get(key) or any(s in p[key] for s in ['Am I eligible to apply for a Personal Loan?','navbar-search','web-assets.metrobank.com.ph','Go to Help center']):raise ValueError('Invalid Metrobank product-specific evidence')
 for n in value['nodes']:
  p=n['payload'];kind=n['kind']
  if kind in prior.SCOPES and p['Bank ID'] not in banks:raise ValueError('Operating parent missing')
  if kind=='PRODUCT' and p.get('Category Mapping Approval Required') and p['Product ID'] not in mappings:raise ValueError('Category approval missing')
  if kind=='SERVICE':
   deps=p['Supporting Product IDs']
   if not deps or any(x not in products or products[x]['Bank ID']!=p['Bank ID'] or products[x]['Service Category ID']!=p['Service ID'] for x in deps):raise ValueError('Unapproved or incompatible service dependency')
  if kind=='RATE' and (p['Product ID'] not in products or p['Bank ID']!=products[p['Product ID']]['Bank ID']):raise ValueError('Rate product parent missing')
 return value

def authorization(packet_path,approval_path,manifest,action='DEPLOY'):
 packet=read(packet_path);approval=read(approval_path)
 if packet['manifest_sha256']!=manifest['manifest_sha256']:raise PermissionError('Approval packet manifest differs')
 if approval.get('explicit_deployment_authorization') is not True or approval.get('action')!=action:raise PermissionError('Explicit final deployment authorization missing')
 if approval.get('origin')!='GENUINE_USER_FINAL_DEPLOYMENT_APPROVAL' or approval.get('reviewer')!='Priencethom':raise PermissionError('Rehearsal metadata is not live authorization')
 date=prior.day(approval.get('actual_approval_date'))
 if not date or not prior.day(manifest['actual_completed_review_date'])<=date<=today():raise PermissionError('Actual deployment approval date required')
 if approval.get('manifest_sha256')!=manifest['manifest_sha256'] or approval.get('approval_packet_sha256')!=sha(packet_path):raise PermissionError('Deployment authorization hash differs')
 if not isinstance(approval.get('actual_user_approval_reference'),str) or len(approval['actual_user_approval_reference'].strip())<12:raise PermissionError('Actual user approval reference required')
 if any(re.search(r'ISOLATED|FIXTURE|REHEARSAL|CODEX|CHATGPT',str(approval.get(k,'')),re.I) for k in ['reviewer','origin','actual_user_approval_reference']):raise PermissionError('Test approval settings forbidden')
 for file,h in packet['artifact_pins'].items():
  if sha(APP/file)!=h:raise PermissionError('Prepared artifact changed since final approval request')
 return packet

def mutation_guard(c,mode,permit=None,action='DEPLOY'):
 name=scalar(c,'SELECT DATABASE()')
 if mode=='ISOLATED_REHEARSAL':
  if not re.fullmatch(PREFIX+r'[0-9a-f]{32}',name):raise PermissionError('Rehearsal cannot target live')
 elif mode=='LIVE_RELEASE':
  manifest=validate_manifest(asof=datetime.date(2026,11,29) if action=='ROLLBACK' else None)
  if name!=LIVE or not permit or permit.get('authorized_database')!=LIVE or permit.get('manifest_sha256')!=manifest['manifest_sha256']:raise PermissionError('Live target needs validated final deployment authorization and maintenance context')
  if permit.get('maintenance_context') is not True:raise PermissionError('Live write protection absent')
  authorization(Path(permit['packet_path']),Path(permit['approval_path']),manifest,action=action)
  for lock in LOCKS:
   if scalar(c,'SELECT IS_USED_LOCK(%s)',(lock,))!=scalar(c,'SELECT CONNECTION_ID()'):raise PermissionError('Live release/import lock absent')
 else:raise PermissionError('Unknown execution scope')

def claims(n):
 p=n['payload'];v={'database_changes':n['changes']}
 if n['kind']=='PRODUCT':v.update({k:p[k] for k in ['Official Product Name','Service Category ID','Eligibility Requirements','Application Requirements','Application Scope','Financial Publication Caveat'] if k in p})
 if n['kind']=='SERVICE':v['approved_supporting_products']=p['Supporting Product IDs']
 if n['kind']=='PROFILE':v['approved_profile']=p['Proposed Profile JSON']
 if n['kind']=='RATE':v.update({k:p[k] for k in ['Value','Rate Period','Conditions','Amount Or Balance Tier','Supported Effective Date','Supported Expiration Date'] if k in p})
 return v

def verify_release(c,baseline,ledger):
 prior.check_owned(c,ledger);actual=fingerprint(c)
 if set(actual)!=set(baseline):raise RuntimeError('Object inventory changed')
 for name,old in baseline.items():
  if actual[name]['schema_sha256']!=old['schema_sha256']:raise RuntimeError('Unauthorized schema change')
  if old['kind']!='BASE TABLE':continue
  ops=[op for op in ledger['ops'] if op['table']==name]
  if not ops:
   if actual[name]!=old:raise RuntimeError('Unrelated records changed: '+name)
   continue
  with c.cursor(dictionary=True) as q:q.execute('SELECT * FROM '+quote(name));rows=q.fetchall();columns=q.column_names
  pk=prior.PK[name];key=lambda row:tuple(str(row[k]) for k in pk)
  restored={key(r):r for r in rows}
  for op in reversed(ops):
   k=key(op['key'])
   if op['before'] is None:restored.pop(k)
   else:restored[k]=op['before']
  encoded=sorted(json.dumps(tuple(r[k] for k in columns),ensure_ascii=True,default=str) for r in restored.values())
  if len(encoded)!=old['records'] or hashlib.sha256('\n'.join(encoded).encode()).hexdigest()!=old['records_sha256']:raise RuntimeError('Original rows not preserved: '+name)
 for table,count in [('sb_operational_banks',34),('sb_operational_profiles',34),('sb_operational_products',49),('sb_operational_services',31),('sb_operational_rates',5)]:
  if actual[table]['records']!=baseline[table]['records']+count:raise RuntimeError('Operational count differs: '+table)
 if scalar(c,"SELECT COUNT(*) FROM sb_operational_profiles p JOIN sb_bank_identities b ON b.bank_id=p.bank_id WHERE JSON_UNQUOTE(JSON_EXTRACT(p.profile_json,'$.classification'))<>b.bank_classification"):raise RuntimeError('Profile classification inconsistent')
 fks=all_foreign_keys(c)
 return {'objects':actual,'foreign_keys':fks,'original_records_preserved':True,'schemas_unchanged':True,'operational_counts':EXPECTED}

def apply(c,mode='ISOLATED_REHEARSAL',permit=None,prior_ledger=None,inject_after=None,durable=None):
 manifest=validate_manifest();mutation_guard(c,mode,permit)
 if prior_ledger:
  if prior_ledger['manifest_sha256']!=manifest['manifest_sha256'] or prior_ledger['execution_scope']!=mode:raise RuntimeError('Replay manifest/execution scope differs')
  prior.check_owned(c,prior_ledger)
  if scalar(c,"SELECT COUNT(*) FROM sb_source_evidence WHERE JSON_UNQUOTE(JSON_EXTRACT(evidence_summary,'$.manifest_sha256'))=%s",(manifest['manifest_sha256'],))!=153:raise RuntimeError('Replay evidence registry differs')
  return {'status':'ALREADY_APPLIED','ledger':prior_ledger}
 c.rollback();before=fingerprint(c);c.rollback()
 if mode=='LIVE_RELEASE':
  packet=read(Path(permit['packet_path']))
  if before!=read(APP/packet['checkpoint_file'])['objects']:raise RuntimeError('Baseline changed after maintenance entry; stop before any mutation')
 if scalar(c,"SELECT COUNT(*) FROM sb_source_evidence WHERE JSON_UNQUOTE(JSON_EXTRACT(evidence_summary,'$.manifest_sha256'))=%s",(manifest['manifest_sha256'],)):raise RuntimeError('Existing release found; supply its protected ledger for duplicate-safe replay')
 c.rollback()
 if mode=='LIVE_RELEASE' and durable is None:raise PermissionError('Protected precommit ledger required')
 ledger={'execution_scope':mode,'manifest_sha256':manifest['manifest_sha256'],'reviewer':manifest['reviewer'],'review_date':manifest['actual_completed_review_date'],'status':'PREPARED','ops':[]}
 ledger['record_specific_owner_decisions']={n['id']:n['approval'] for n in manifest['nodes']}
 if mode=='LIVE_RELEASE':
  approval=read(Path(permit['approval_path']))
  ledger['actual_final_deployment_approval']={k:approval[k] for k in ['reviewer','actual_approval_date','actual_user_approval_reference','manifest_sha256','approval_packet_sha256','origin','action']}
  ledger['actual_final_deployment_approval']['approval_file_sha256']=sha(Path(permit['approval_path']))
 proposal={'nodes':sorted(manifest['nodes'],key=lambda n:(prior.ORDER[n['kind']],n['id'])),'counts':EXPECTED}
 decisions={n['id']:decision(n) for n in manifest['nodes']};sourceids={};applied=0
 def evidence(n):
  p=n['payload'];file=p['Archive File'];checksum=p['Archive SHA256']
  if n['sources'].get(file)!=checksum:raise RuntimeError('Primary evidence not pinned')
  sk=(file,checksum)
  if sk not in sourceids:
   matches=query(c,'SELECT source_file_id FROM sb_source_files WHERE source_file=%s AND source_sha256=%s',sk)
   if len(matches)>1:raise RuntimeError('Ambiguous source file')
   sourceids[sk]=matches[0][0] if matches else prior.own_insert(c,ledger,'sb_source_files',{'source_file':file,'source_sha256':checksum,'source_kind':'DOCUMENT'})['source_file_id']
  d=decisions[n['id']]
  summary={'review_record':n['id'],'manifest_sha256':manifest['manifest_sha256'],'final_node_sha256':n['sha256'],'execution_scope':mode,'review_origin':'GENUINE_OWNER_SCOPE_REVIEW','approved_claim':claims(n),'source_archives':n['sources']}
  if mode=='ISOLATED_REHEARSAL':summary['isolated_rehearsal']=True
  else:summary['final_deployment_approval']={k:ledger['actual_final_deployment_approval'][k] for k in ['actual_approval_date','approval_packet_sha256','approval_file_sha256']}
  value={'source_file_id':sourceids[sk],'source_url':p['Official Source URL'],'subject_bank_id':p['Bank ID'],'evidence_scope':prior.SCOPES[n['kind']],'verification_status':'VERIFIED','evidence_summary':json.dumps(summary,ensure_ascii=False,default=str),'reviewed_by':d['Reviewer Identity'],'verified_on':prior.day(d['Actual Verification Date']),'valid_until':prior.day(d['Approved Valid Until'])}
  return prior.own_insert(c,ledger,'sb_source_evidence',value)['evidence_id']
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
  result=verify_release(c,before,ledger)
  ledger['counts']=EXPECTED
  if durable:durable(ledger)
  c.commit();ledger['status']='COMMITTED';return {'status':mode+'_APPLIED','ledger':ledger,'validation':result}
 except Exception:c.rollback();raise

def undo(c,ledger,mode,permit=None):
 mutation_guard(c,mode,permit,action='ROLLBACK')
 if ledger['execution_scope']!=mode or ledger['manifest_sha256']!=read(MANIFEST)['manifest_sha256']:raise PermissionError('Rollback ledger belongs to another execution scope/manifest')
 c.rollback()
 try:
  c.start_transaction();prior.check_owned(c,ledger)
  for op in reversed(ledger['ops']):
   table=op['table'];key=op['key']
   if op['before'] is None:
    with c.cursor() as q:q.execute('DELETE FROM '+quote(table)+' WHERE '+' AND '.join(quote(k)+'=%s' for k in prior.PK[table]),tuple(key[k] for k in prior.PK[table]))
   else:
    values={k:v for k,v in op['before'].items() if k not in prior.PK[table]}
    with c.cursor() as q:q.execute('UPDATE '+quote(table)+' SET '+','.join(quote(k)+'=%s' for k in values)+' WHERE '+' AND '.join(quote(k)+'=%s' for k in prior.PK[table]),tuple(values.values())+tuple(key[k] for k in prior.PK[table]))
  all_foreign_keys(c);c.commit()
 except Exception:c.rollback();raise

def rollback_isolated(c,ledger):return undo(c,ledger,'ISOLATED_REHEARSAL')

def rollback_live(packet_path,approval_path,ledger_reference):
 manifest=validate_manifest(asof=datetime.date(2026,11,29));authorization(packet_path,approval_path,manifest,action='ROLLBACK')
 ledger=unprotect(read(ledger_reference))
 if ledger['execution_scope']!='LIVE_RELEASE':raise PermissionError('An isolated rehearsal ledger cannot enter live rollback')
 with paused_application_processes(),connect() as c,release_locks(c),application_read_barrier(LIVE):
  permit={'authorized_database':LIVE,'manifest_sha256':manifest['manifest_sha256'],'maintenance_context':True,'packet_path':str(packet_path),'approval_path':str(approval_path)}
  undo(c,ledger,'LIVE_RELEASE',permit)
  write(VALIDATION/'LIVE_ROLLBACK_RESULT.json',{'manifest_sha256':manifest['manifest_sha256'],'rolled_back_utc':stamp(),'source_ledger_sha256':read(ledger_reference)['sha256']})

def deploy(packet_path,approval_path):
 manifest=validate_manifest();packet=authorization(packet_path,approval_path,manifest)
 base=read(APP/packet['checkpoint_file']);restore=read(APP/packet['restore_proof_file'])
 if not restore.get('restored_all_objects') or restore['checkpoint_sha256']!=sha(APP/packet['checkpoint_file']):raise PermissionError('Selected checkpoint has not been restore tested')
 unprotect(base['checkpoint'])
 # Called only after actual final authorization; preparation does not enter this context.
 with paused_application_processes() as paused,connect() as c,release_locks(c),application_read_barrier(LIVE) as barrier:
  if fingerprint(c)!=base['objects']:raise RuntimeError('Final locked baseline changed; stop and refresh/retest the checkpoint')
  c.rollback()
  permit={'authorized_database':LIVE,'manifest_sha256':manifest['manifest_sha256'],'maintenance_context':True,'packet_path':str(packet_path),'approval_path':str(approval_path)}
  private_refs=[]
  def durable(ledger):private_refs.append(protect(ledger,'live_release_PREPARED'))
  result=apply(c,'LIVE_RELEASE',permit=permit,durable=durable)
  committed=protect(result['ledger'],'live_release_COMMITTED')
  write(VALIDATION/'LIVE_DEPLOYMENT_REFERENCE.json',{'manifest_sha256':manifest['manifest_sha256'],'prepared_ledgers':private_refs,'committed_ledger':committed,'paused_application_pids':paused,'protected_tables':barrier['protected_tables'],'committed_utc':stamp()})
  return result

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('action',choices=['validate','deploy','rollback']);parser.add_argument('--packet');parser.add_argument('--approval');parser.add_argument('--ledger-reference');args=parser.parse_args()
 if args.action=='validate':print(json.dumps({'manifest':validate_manifest()['manifest_sha256'],'counts':EXPECTED,'live_writes':False}))
 else:
  if not args.packet or not args.approval:parser.error('Separate actual final approval and pinned approval packet are required')
  if args.action=='rollback':
   if not args.ledger_reference:parser.error('Protected live ledger reference is required')
   rollback_live(Path(args.packet),Path(args.approval),Path(args.ledger_reference));print(json.dumps({'status':'ROLLED_BACK'}))
  else:
   result=deploy(Path(args.packet),Path(args.approval));print(json.dumps({'status':result['status']}))
