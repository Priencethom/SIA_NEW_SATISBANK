"""Build Phase 10 record audits/candidates from frozen live exports and official evidence."""
import collections,csv,datetime,hashlib,json,re
from pathlib import Path
from evidence_audit import *
from mapping_decisions import build as mapping_review
def csvwrite(p,rows,headers=None):
 p.parent.mkdir(parents=True,exist_ok=True);headers=headers or list(dict.fromkeys(k for r in rows for k in r)) or ['Issue Type','Record IDs','Action']
 with p.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=headers,lineterminator='\n');w.writeheader()
  for r in rows:w.writerow({k:'' if r.get(k) is None else json.dumps(r[k],ensure_ascii=False,separators=(',',':')) if isinstance(r[k],(dict,list)) else str(r[k]) for k in headers})
def proof_status(sid):
 s=STAGE[sid];e=EVIDENCE.get(s.get('source_evidence_id'),{})
 return e.get('verification_status','UNVERIFIED')
def provenance(sid):return 'PHASE9_IMPORT' if owned('sb_stage_records',sid) else 'LEGACY_RETAINED'
def list_status(record_id):
 return [r['Phase7_Status'] for r in BY_ORIGINAL.get(record_id,[])]
def old_name(pid):
 return LIVE_PRODUCTS.get(pid,{}).get('product_name')
def candidate_context(kind,r,source,missing,status,**kwargs):
 bid=r.get('bank_id');pid=r.get('product_id');sid=r['stage_id']
 return candidate('P10-'+kind+'-'+str(sid),kind,bid,pid,sid,status,missing,
  **{'Record ID':r.get('rate_id') or r.get('fee_id') or pid,'Bank Name':BANKS.get(bid,{}).get('official_name'),
     'Product Name':VERSIONS.get(pid,{}).get('official_product_name') or old_name(pid) or DATA[sid].get('product_name'),
     'Legacy Or New':provenance(sid),'Evidence Status':proof_status(sid),**source_fields(source),**kwargs})
def financial(kind):
 table='sb_stage_rates' if kind=='RATE' else 'sb_stage_fees';audits=[];candidates=[]
 for r in TABLE[table]:
  sid=r['stage_id'];rid=r['rate_id'] if kind=='RATE' else r['fee_id'];d=DATA[sid];c=claim_for_stage(sid,rid)
  url,key=source_for_stage(sid);prior_status=d.get('Phase7_Status');statuses=[prior_status] if prior_status else list_status(rid)
  expired=bool(day(r['expiration_date']) and day(r['expiration_date'])<ASOF)
  status=node_status(statuses,expired)
  supported,how=claim_fresh_support(c['Record_ID']) if c else (False,'NO_TRACEABLE_CLAIM')
  # A date merely present in the source row is not treated as an effective-date proof.
  date_ok=bool(c and explicit_date_support(c,r['effective_date']) and supported)
  pid=r.get('product_id');pid_ok=bool(pid in LIVE_PRODUCTS and LIVE_PRODUCTS[pid]['bank_id']==r['bank_id'])
  currency_ok=bool(re.fullmatch('[A-Z]{3}',str(r.get('currency') or '')))
  if kind=='RATE':
   value=number(r.get('annual_rate')) if r.get('rate_period')=='ANNUAL' else number(r.get('monthly_rate'))
   has_value=value is not None or number(r.get('minimum_rate')) is not None or number(r.get('maximum_rate')) is not None
   period_ok=r.get('rate_period') in {'ANNUAL','MONTHLY'} and r.get('rate_unit')=='PERCENTAGE_POINTS'
   tier=r.get('tier_raw')
   if tier and tier.startswith('{'):
    try:tier_known=any(v not in (None,'','NOT_DISCLOSED') for v in json.loads(tier).values())
    except ValueError:tier_known=False
   else:tier_known=bool(tier and norm(tier) not in {'unknown','n/a','not stated'})
   condition_known=bool(r.get('conditions_raw'))
   description=r.get('published_rate_raw')
  else:
   value=number(r.get('fee_amount'))
   amount_fields=['fee_amount','initial_deposit','maintaining_balance','balance_to_earn_interest']
   has_value=any(number(r.get(k)) is not None for k in amount_fields)
   # Percentage schedules remain percentages; do not coerce them into money.
   percentage=bool(c and str(c.get('Unit') or '').startswith('PERCENT'))
   has_value=has_value or bool(percentage and number(c.get('Numeric_Value')) is not None)
   period_ok=True;tier_known=True;condition_known=bool(r.get('conditions_raw'));description=r.get('fee_schedule_raw')
  applicable_product=r.get('scope_type')=='PRODUCT' or r.get('product_mapping_status') not in {'NOT_APPLICABLE'}
  missing=[]
  if not pid_ok and applicable_product:missing.append('Correct approved product mapping')
  if not has_value:missing.append('Explicit financial value or fully labelled schedule')
  if not currency_ok:missing.append('Explicit denomination/currency')
  if not period_ok:missing.append('Rate period/unit and annual-versus-monthly basis')
  if kind=='RATE' and not tier_known:missing.append('Applicable balance tier/tenor/explicit flat-rate scope')
  if not condition_known:missing.append('Complete conditions/client/channel/frequency scope')
  if not supported:missing.append('Current record-specific official-source value/period proof')
  if not date_ok:missing.append('Source-supported effective date; access/as-of/publication dates are not substituted')
  if date_ok and day(r['effective_date'])>ASOF:missing.append('Term not yet effective')
  factual_ready=not missing and status not in {'Conflicting Information','Historical','Expired','Not Applicable'}
  if factual_ready:status='Ready for Review'
  if status=='Requires Additional Evidence' and not has_value and supported and c and c.get('Value_State')=='NOT_PUBLICLY_DISCLOSED':
   # Preserve the older collection disposition, explicitly qualified as not independently confirmed.
   status='Not Publicly Disclosed'
  missing+=['Current operating-bank proof','Real reviewer approval and scope-matched VERIFIED evidence','Explicit approved verification/validity dates']
  if pid:missing.append('Approved released product parent')
  audit={**r,'Stage ID':sid,'Record ID':rid,'Legacy Or New':provenance(sid),'Bank Name':BANKS.get(r['bank_id'],{}).get('official_name'),
    'Prior Claim IDs':' | '.join(x['Record_ID'] for x in BY_ORIGINAL.get(rid,[])) if not prior_status else d.get('Record_ID'),
    'Prior Collection Status':' | '.join(sorted(set(statuses))),'Phase10 Status':status,
    'Same-Bank Product FK Valid':pid_ok,'Product Mapping Not Applicable':not applicable_product,
    'Financial Value Present':has_value,'Currency Explicit':currency_ok,'Rate Period Supported':period_ok,
    'Tier Or Tenor Disclosed':tier_known,'Scoped Current Value Supported':supported,'Current Evidence Assessment':how,
    'Stored Effective Date':r['effective_date'],'Effective Date Semantics Verified':date_ok,
    'Verified Effective Date':r['effective_date'] if date_ok else None,'Source Access Used As Effective':False,
    'Financial Terms Complete For Human Review':bool(factual_ready),'Current Financial Validity Established':False,'Operationally Eligible':False,
    'Recorded Disclosure Statement':description,'Missing Requirements':' | '.join(missing),
    'Prior NPD Caveat':'Legacy/previously reported undisclosed classification, not proof that no public disclosure exists anywhere' if status=='Not Publicly Disclosed' else None,
    **source_fields(url)}
  audits.append(audit)
  kwargs={'Currency':r.get('currency'),'Published Value':description,'Numeric Value':value,
    'Stored Effective Date':r['effective_date'],'Verified Effective Date':r['effective_date'] if date_ok else None,
    'Expiration Date':r['expiration_date'],'Scoped Current Value Supported':supported,
    'Financial Terms Complete For Human Review':bool(factual_ready),'Current Financial Validity Established':False,'Product Mapping Not Applicable':not applicable_product,
    'Proposed Category ID':r.get('service_id'),'Conditions':r.get('conditions_raw'),'Scope Type':r.get('scope_type')}
  if kind=='RATE':kwargs.update({'Rate Period':r['rate_period'],'Rate Unit':r['rate_unit'],'Rate Type':r.get('rate_type_raw'),'Balance Tier Or Tenor':r['tier_raw']})
  else:
   kwargs.update({'Opening Deposit':number(r.get('initial_deposit')),'Maintaining Balance':number(r.get('maintaining_balance')),'Minimum Balance To Earn Interest':number(r.get('balance_to_earn_interest')),'Fee Frequency':r.get('frequency_raw'),'Fee Unit':c.get('Unit') if c else None})
  candidates.append(candidate_context(kind,r,url,missing,status,**kwargs))
 return audits,candidates
def products(mapping):
 audits=[];candidates=[];mapping_by={r['Product ID']:r for r in mapping}
 for r in TABLE['sb_stage_products']:
  pid=r['product_id'];sid=r['stage_id'];p=PRODUCTS.get(pid,{});v=VERSIONS.get(pid,{})
  original,present,url,dedicated=identity_support(pid)
  elig,docs=product_requirements(pid) if pid in PRODUCTS else (False,False)
  service=(v.get('service_id') or mapping_by.get(pid,{}).get('Proposed Category ID')) if v else r.get('service_id')
  proposed_name=v.get('official_product_name') or r['product_name']
  name_diff=bool(v and words(r['product_name'])!=words(v['official_product_name']))
  status='Requires Additional Evidence';missing=[]
  if pid is None:
   status='Rejected';missing.append('Named product ID: legacy category disclosure is not a specific contract')
  else:
   if not original:missing.append('Independent named-product proof')
   if not present:missing.append('Current official named offering context')
   if not service:missing.append('Supported canonical category mapping')
   if not elig:missing.append('Product-specific customer eligibility')
   if not docs:missing.append('Product-specific borrower/application documents')
   if name_diff:missing.append('Canonical/publication-name reconciliation without overwriting either version')
   if pid in {'PRD-0026','PRD-0266'}:missing.append('Menu/contact mention does not establish an actively offered product')
   if not missing:status='Ready for Review'
  missing+=['Current operating-bank proof','Real reviewer and operational verification/validity approval','Pangasinan product applicability, if claimed']
  source_sid=v.get('stage_id',sid)
  audit={**r,'Stage ID':sid,'Bank Name':BANKS.get(r['bank_id'],{}).get('official_name'),'Legacy Or New':provenance(sid),
   'Publication Version Stage ID':v.get('stage_id'),'Publication Name':v.get('official_product_name'),
   'Canonical Name Differs From Publication':name_diff,'Independent Identity Support':original,'Current Name Found':present,
   'Dedicated Product Scope':dedicated,'Eligibility Supported':elig,'Application Documents Supported':docs,
   'Proposed Category ID':service,'Live Category ID':r.get('service_id'),'Phase10 Status':status,
   'Missing Requirements':' | '.join(missing),**source_fields(url)}
  audits.append(audit)
  c=candidate('P10-PRODUCT-'+str(sid),'PRODUCT',r['bank_id'],pid,sid,status,missing,**{
    'Bank Name':BANKS.get(r['bank_id'],{}).get('official_name'),'Product Name':proposed_name,
    'Canonical Name':r['product_name'],'Name Reconciliation Required':name_diff,'Publication Version Stage ID':v.get('stage_id'),
    'Legacy Or New':provenance(sid),'Proposed Category ID':service,'Existing Category ID':r.get('service_id'),'Existing Publication Category ID':v.get('service_id'),'Category Mapping Requires Approval':bool(v and not v.get('service_id') and service),
    'Evidence Status':proof_status(source_sid),'Eligibility Supported':elig,'Application Documents Supported':docs,**source_fields(url)})
  candidates.append(c)
 return audits,candidates
def service_records():
 audits=[];candidates=[];groups=collections.defaultdict(list)
 for r in TABLE['sb_stage_service_evidence']:
  if r['bank_id'] and r['service_id']:groups[(r['bank_id'],r['service_id'])].append(r)
 for r in TABLE['sb_stage_service_evidence']:
  sid=r['stage_id'];url,key=source_for_stage(sid);members=groups.get((r['bank_id'],r['service_id']),[])
  reported={x['availability'] for x in members}
  conflict='Available' in reported and 'Not Available' in reported
  status='Conflicting Information' if conflict else 'Requires Additional Evidence'
  missing=['Current service-specific availability proof','Eligibility/geographic/channel scope','Current operating-bank proof','Real reviewer and operational validity approval']
  if not r.get('service_id'):missing.insert(0,'Canonical service mapping')
  if not r.get('bank_id'):status='Rejected';missing.insert(0,'Resolved canonical bank identity')
  if len(members)>1:missing.insert(0,'Consolidate repeated source claims for the same bank/service key')
  audit={**r,'Stage ID':sid,'Legacy Or New':provenance(sid),'Bank Name':BANKS.get(r.get('bank_id'),{}).get('official_name'),
   'Bank-Service Claim Count':len(members),'Reported Availability Conflict':conflict,'Phase10 Status':status,
   'Availability Not Inferred From Classification':True,'Missing Requirements':' | '.join(missing),**source_fields(url)}
  audits.append(audit)
  candidates.append(candidate_context('SERVICE',r,url,missing,status,**{'Service ID':r.get('service_id'),'Proposed Category ID':r.get('service_id'),'Service Label':r['raw_service_category'],'Reported Availability':r['availability'],'Repeated Claim Count':len(members),'Current Financial Validity Established':False}))
 return audits,candidates
def classification():
 fetch=next(r for r in FETCH.values() if 'Institutions' in r['URL'] and '$select=' in r['URL'])
 codefetch=next(r for r in FETCH.values() if 'Financial%20Institution' in r['URL'])
 entries=read(APP/fetch['Archive_File'])['value'];codes={str(int(r['Code'])):r['Title'].strip(' -') for r in read(APP/codefetch['Archive_File'])['value']}
 old={r['Bank_ID']:r for r in read(APP/'datasets/03_Cleaned_Data/Phase_07_Validation/Bank_Identity_Class.json')}
 byid={r['Id']:r for r in entries}
 result=[];allbanks=[]
 history={
 'SB-002':('https://www.aub.com.ph/investorRelationsServlet?fileDir=%2Faubph%2FInvestorRelations%2FAnnualReports%2F&fileName=aub_annualreport2012.pdf',None,'2012 approval/2013 transition evidence; no day-level operating date inferred'),
 'SB-004':('https://www.bsp.gov.ph/Regulations/Issuances/2022/CL-2022-077.pdf','2022-11-02','BSP circular confirms same corporate identity and commencement as a universal bank'),
 'SB-016':('https://www.bsp.gov.ph/Lists/Report%20on%20the%20Philippine%20Financial%20System/Attachments/8/StatRep_2Sem2012.pdf','2012-08-01','BSP statutory report records the universal-bank upgrade and commencement date'),
 'SB-027':('https://www.philtrustbank.com/sites/default/files/company-disclosure/2026_Definitive__Information_Statement.pdf','2007-06-05','Official bank financial disclosures record universal-bank authority in 2007')}
 for bid,b in BANKS.items():
  source=byid.get(old[bid]['BSP_Institution_ID']);code=str(source['InstitutionTypeID2']) if source else None
  label=codes.get(code);canonical=b['bank_classification']
  supported=bool(source and code in codes)
  allbanks.append({'Bank ID':bid,'Canonical Name':b['official_name'],'BSP Institution ID':source['Id'] if source else None,'BSP Official Name':source['Title'] if source else None,'BSP Code':code,'BSP Classification':label,'Canonical Classification':canonical,'Current Identity Matched':supported,'Record Modified':source.get('Modified') if source else None,**source_fields(fetch['URL'])})
  if bid not in history:continue
  hu,hd,note=history[bid];h=FETCH.get(hu,{})
  # Historical dates are taken from explicit dated official statements, not from access/modified dates.
  context=fresh_text(hu)
  if hd and not any(v in norm(context) for v in [norm(day(hd).strftime('%B ')+str(day(hd).day)+', '+str(day(hd).year)),norm(str(day(hd).day)+' '+day(hd).strftime('%B %Y'))]):
   # Keep a separately sourced date review note if formatting cannot be safely matched.
   date_status='EXPLICIT_HISTORICAL_STATEMENT_REQUIRES_DATE_FORMAT_REVIEW'
  else:date_status='EXPLICIT_HISTORICAL_STATEMENT' if hd else 'YEAR_LEVEL_ONLY_NO_EFFECTIVE_DAY_ASSIGNED'
  result.append({'Bank ID':bid,'Canonical Bank Name':b['official_name'],'BSP Official Bank Name':source['Title'],'BSP Institution ID':source['Id'],
   'Existing Classification':canonical,'Proposed Classification':'Universal Bank' if code=='2' else label,
   'Current BSP Classification Code':code,'Current BSP Classification Label':label,
   'Current BSP Source URL':fetch['URL'],'Classification Dictionary URL':codefetch['URL'],
   'Evidence ID':fetch['Evidence_ID'],'Archive File':fetch['Archive_File'],'Archive SHA256':fetch['Archive_SHA256'],
   'Record Modified (not effective date)':source['Modified'],'Access UTC':fetch['Access_UTC'],
   'Historical Source URL':hu,'Historical Evidence ID':h.get('Evidence_ID'),'Historical Context':note,
   'Historical Upgrade Date Reported':hd,'Historical Date Verification':date_status,
   'Root Cause Assessment':'Outdated retained commercial-bank classification; same regulator institution identity, not a bank-ID mismatch',
   'Mapping Confidence':'High — explicit current regulator subtype code, joined to current dictionary',
   'Review Status':'Proposed Correction — Pending Explicit Approval','Live Classification Changed':False,'Current Operating Status Inferred':False})
 if len(result)!=4:raise RuntimeError('Four-bank conflict cohort mismatch')
 return result,allbanks
def bank_records(classifications,allbanks):
 classids={r['Bank ID'] for r in classifications};ident={r['Bank ID']:r for r in allbanks};audits=[];candidates=[]
 for r in TABLE['sb_stage_bank_evidence']:
  sid=r['stage_id'];url,key=source_for_stage(sid);bid=r['bank_id']
  audits.append({**r,'Stage ID':sid,'Legacy Or New':provenance(sid),'Current BSP Identity Matched':ident.get(bid,{}).get('Current Identity Matched',False),
   'Phase10 Status':'Conflicting Information' if bid in classids else 'Requires Additional Evidence' if bid else 'Rejected',
   'Current Operation Proof':'Regulatory identity/classification listing is not automatically a current-operation release approval',**source_fields(url)})
 for bid,b in BANKS.items():
  r=ident[bid];status='Conflicting Information' if bid in classids else 'Requires Additional Evidence'
  missing=['Current-operation evidence scoped for operational release','Real reviewer and explicit approval','Verified-on/valid-until evidence horizon']
  if bid in classids:missing.insert(0,'Approve regulator-supported classification correction')
  candidates.append(candidate('P10-BANK-'+bid,'BANK',bid,None,None,status,missing,**{'Bank Name':b['official_name'],'Canonical Classification':b['bank_classification'],'Proposed Classification':next((x['Proposed Classification'] for x in classifications if x['Bank ID']==bid),b['bank_classification']),'BSP Institution ID':r['BSP Institution ID'],'Current Identity Matched':r['Current Identity Matched'],**source_fields(r['Official Source URL'])}))
  candidates.append(candidate('P10-PROFILE-'+bid,'PROFILE',bid,None,None,'Requires Additional Evidence',
   ['Official scoped description/website/profile review','Approved operating bank parent','Real profile reviewer/validity approval'],**{'Bank Name':b['official_name']}))
 return audits,candidates
def source_records():
 result=[]
 for e in TABLE['sb_source_evidence']:
  sf=FILES.get(e.get('source_file_id'),{});path=sf.get('source_file')
  candidates=[APP/path,APP/'datasets'/path] if path else []
  found=next((p for p in candidates if p.is_file()),None)
  archive_ok=bool(found and hashlib.sha256(found.read_bytes()).hexdigest()==sf.get('source_sha256'))
  linked=[s for s in TABLE['sb_stage_records'] if s.get('source_evidence_id')==e['evidence_id']]
  h=FETCH.get(e['source_url'],{})
  result.append({'Source Registry Evidence ID':e['evidence_id'],'Bank ID':e.get('subject_bank_id'),'Scope':e['evidence_scope'],
   'Legacy Or New':'PHASE9_IMPORT' if owned('sb_source_evidence',e['evidence_id']) else 'LEGACY_RETAINED',
   'Existing Verification Status':e['verification_status'],'Existing Reviewer':e.get('reviewed_by'),'Existing Verified On':e.get('verified_on'),'Existing Valid Until':e.get('valid_until'),
   'Source File ID':e.get('source_file_id'),'Source File':path,'Source File SHA256 Valid':archive_ok,
   'Linked Staging Rows':len(linked),'Direct Source Row':e.get('source_row'),
   'Summary Contains Locator':bool(re.search(r'Locator|locator|page|section',e['evidence_summary'],re.I)),
   'Operational Review Metadata Complete':bool(e.get('reviewed_by') and e.get('verified_on') and e.get('valid_until') and e['verification_status']=='VERIFIED'),
   'Current Capture Result':h.get('Fetch_Result','NO_CURRENT_CAPTURE'),'Current Capture Does Not Grant VERIFIED':True,
   **source_fields(e['source_url'])})
 return result
def legacy_mapping_proposals():
 decisions=read(APP/'datasets/03_Cleaned_Data/Phase_06_Standardization/Product_Mappings.json')
 live={r['rate_id']:r for r in TABLE['sb_stage_rates']};live.update({r['fee_id']:r for r in TABLE['sb_stage_fees']})
 result=[]
 for m in decisions:
  rid=m['Original_Record_ID']
  if rid not in live:continue
  r=live[rid];proposed=m.get('Product_ID');p=PRODUCTS.get(proposed,{})
  supported=bool(proposed in LIVE_PRODUCTS and LIVE_PRODUCTS[proposed]['bank_id']==r['bank_id'] and p.get('Phase7_Identity_Result')=='SUPPORTED_PUBLISHED_IDENTITY')
  result.append({'Record ID':rid,'Dataset':'Interest Rates' if rid.startswith('RT-') else 'Fees and Balances','Bank ID':r['bank_id'],'Existing Product ID':r['product_id'],'Phase8 Cleaned Mapping':proposed,
    'Proposed Product ID':proposed if supported else None,'Proposed Product Exists In Live Registry':proposed in LIVE_PRODUCTS if proposed else False,
    'Identity Evidence Supported':supported,'Existing Mapping Changed':False,
    'Review Status':'Proposed Mapping — Pending Approval' if supported and r['product_id']!=proposed else 'Identity Mapping Retained; Financial Value Unverified' if supported else 'Requires Additional Evidence / No Forced Link',
    'Reason':m['Mapping_Status'],'Financial Value Verified By Mapping':False})
 return result
def duplicates_and_conflicts():
 groups=collections.defaultdict(list);conflicts=collections.defaultdict(set)
 for kind,table in [('RATE','sb_stage_rates'),('FEE','sb_stage_fees')]:
  for r in TABLE[table]:
   d=DATA[r['stage_id']];rid=r.get('rate_id') or r.get('fee_id')
   desc=r.get('published_rate_raw') if kind=='RATE' else r.get('fee_schedule_raw')
   numeric=number(r.get('annual_rate')) if kind=='RATE' else number(r.get('fee_amount'))
   if numeric is None:continue
   # NULL product references retain the original product/category name; unknowns are not deduplicated by absence.
   key=(kind,r['bank_id'],r.get('product_id') or d.get('product_name'),d.get('product_category'),d.get('Attribute') or d.get('fee_category'),d.get('Field') or d.get('fee_name'),r.get('scope_type'),r.get('currency'),r.get('rate_period'),r.get('rate_type_raw'),r.get('tier_raw'),r.get('fee_category_raw'),r.get('frequency_raw'),r.get('conditions_raw'),r.get('effective_date'),r.get('expiration_date'))
   groups[(key,numeric)].append(rid);conflicts[key].add(numeric)
 return [{'Issue Type':'Exact scoped numeric repetition','Record IDs':' | '.join(ids),'Records':len(ids),'Action':'Review provenance; do not delete or collapse different scopes'} for k,ids in groups.items() if len(ids)>1]+[{'Issue Type':'Conflicting numeric disclosures in identical comparison scope','Comparison Key':str(k),'Values':sorted(v),'Action':'Requires authoritative effective-date adjudication'} for k,v in conflicts.items() if len(v)>1]
def build():
 mapping=mapping_review();classes,bankids=classification()
 pa,pc=products(mapping);ra,rc=financial('RATE');fa,fc=financial('FEE');sa,sc=service_records();ba,bc=bank_records(classes,bankids);sources=source_records()
 versions=[]
 for r in TABLE['sb_sp_product_versions']:
  p=next(x for x in pa if x['product_id']==r['product_id'])
  versions.append({**r,'Bank Name':BANKS[r['bank_id']]['official_name'],'Current Source Name Found':p['Current Name Found'],'Canonical Name Differs':p['Canonical Name Differs From Publication'],'Phase10 Status':p['Phase10 Status'],**source_fields(p['Official Source URL'])})
 candidates=pc+rc+fc+sc+bc
 if len(candidates)!=3331 or len({r['Candidate ID'] for r in candidates})!=3331:raise RuntimeError('Candidate/audit reconciliation failed')
 for r in candidates:r['Operational Insert Eligible']=assert_operational_gate(r)
 datasets={'products':pa,'publication_versions':versions,'interest_rates':ra,'fees_balances':fa,'services':sa,'banks':ba,'source_evidence':sources,
 'classification_review':classes,'bank_identity_review':bankids,'mapping_review':mapping,'legacy_mapping_proposals':legacy_mapping_proposals(),
 'duplicate_review':duplicates_and_conflicts(),'candidates':candidates}
 for name,rows in datasets.items():
  write(OUT/'cleaned'/(name+'.json'),rows);csvwrite(OUT/'cleaned'/(name+'.csv'),rows)
 csvwrite(OUT/'OPERATIONAL_RELEASE_CANDIDATES.csv',candidates)
 summary={'audited':{k:len(v) for k,v in datasets.items()},'candidate_statuses':dict(collections.Counter(r['Candidate Status'] for r in candidates)),
  'candidate_statuses_by_type':{kind:dict(collections.Counter(r['Candidate Status'] for r in candidates if r['Entity Type']==kind)) for kind in ['BANK','PROFILE','PRODUCT','SERVICE','RATE','FEE']},
  'operational_insert_eligible':sum(r['Operational Insert Eligible'] for r in candidates),
  'reviewable_fact_packages':sum(r['Candidate Status']=='Ready for Review' for r in candidates),
  'category_proposals':sum(bool(r['Proposed Category ID']) for r in mapping),'category_unresolved':sum(not r['Proposed Category ID'] for r in mapping),
  'source_current_fetch_statuses':dict(collections.Counter(r['Fetch_Result'] for r in read(OUT/'evidence/SOURCE_FETCH_RESULTS.json'))),
  'financial_effective_dates':{'rates_stored':sum(bool(r['Stored Effective Date']) for r in ra),'rates_source_supported':sum(r['Effective Date Semantics Verified'] for r in ra),'fees_stored':sum(bool(r['Stored Effective Date']) for r in fa),'fees_source_supported':sum(r['Effective Date Semantics Verified'] for r in fa)},
  'current_operational_counts':read(OUT/'validation/baseline_reconciliation.json')['operational_counts'],
  'live_data_modified':False}
 write(OUT/'cleaned/AUDIT_SUMMARY.json',summary)
 print(json.dumps(summary,ensure_ascii=False))
if __name__=='__main__':build()
