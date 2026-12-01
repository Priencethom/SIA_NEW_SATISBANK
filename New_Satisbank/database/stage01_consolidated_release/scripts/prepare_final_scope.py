"""Necessary Stage1 corrections under the owner's 2026-11-29 conditional review."""
import copy,datetime,hashlib,json,re,sys
from pathlib import Path
from bs4 import BeautifulSoup,NavigableString
from stage1_common import APP,OUT,A,read,write,jhash,sha
ROOT=OUT/'final_review';REVIEW_DATE=datetime.date(2026,11,29);REVIEWER='Priencethom'
ORIGINAL='1de18b2707ae03fc7217ea6bca2bb3fd70cfa902f6eefaa6a69e6529fa7baf6e'
def bounded(path):
 soup=BeautifulSoup(path.read_bytes(),'html.parser')
 for t in soup(['script','style','noscript','nav','header','footer']):t.decompose()
 main=soup.find('main') or soup.find('article') or soup.body or soup;h1=main.find('h1')
 if not h1:return ''
 parts=[]
 for node in h1.next_elements:
  if not isinstance(node,NavigableString):continue
  v=str(node).strip()
  if not v:continue
  heading=node.find_parent(['h1','h2','h3','h4']);title=heading.get_text(' ',strip=True).casefold() if heading else ''
  if title=='keep exploring' or title.startswith('got questions'):break
  parts.append(v)
 return '\n'.join(parts)
def segment(text,start,end=None):
 text=re.sub(r'\s+',' ',text)
 m=re.search(start,text,re.I)
 if not m:return None
 tail=text[m.start():]
 if end:
  e=re.search(end,tail[m.end()-m.start():],re.I)
  if e:tail=tail[:m.end()-m.start()+e.start()]
 return re.sub(r'\s+',' ',tail).strip()
def fetch(url,key,params=None):
 import requests
 folder=ROOT/'evidence';folder.mkdir(parents=True,exist_ok=True)
 meta=folder/(key+'.json')
 if meta.exists():return read(meta)
 response=requests.get(url,params=params,timeout=25,headers={'User-Agent':'SatisBank-Stage1-Targeted-Validation'})
 response.raise_for_status();path=folder/(key+('.jsonbody' if 'json' in response.headers.get('Content-Type','') else '.html'));path.write_bytes(response.content)
 value={'URL':url,'Actual URL':response.url,'Access UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'Archive File':path.relative_to(APP).as_posix(),'Archive SHA256':sha(path)}
 write(meta,value);return value
def main():
 ROOT.mkdir(exist_ok=True);manifest=read(OUT/'PROPOSED_RELEASE_MANIFEST.json')
 assert manifest['package_sha256']==ORIGINAL
 nodes=copy.deepcopy(manifest['nodes']);byprod={n['payload']['Product ID']:n for n in nodes if n['kind']=='PRODUCT'}
 tonik=fetch('https://tonikbank.com/deposit-interest-rates/','tonik_current_rate_schedule')
 soup=BeautifulSoup((APP/tonik['Archive File']).read_bytes(),'html.parser')
 for tag in soup(['script','style','noscript']):tag.decompose()
 schedule=soup.get_text(' ',strip=True)
 assert re.search(r'effective August 24,\s*2026',schedule,re.I)
 tables=soup.find_all('table');td=next(t for t in tables if '6 months' in t.get_text() and '24 months' in t.get_text())
 rates={}
 for tr in td.find_all('tr'):
  cells=[c.get_text(' ',strip=True) for c in tr.find_all(['td','th'])]
  if cells and re.fullmatch(r'(6|9|12|18|24)\s*months',cells[0],re.I):
   rates[int(cells[0].split()[0])]=float(re.match(r'(\d+(?:\.\d+)?)',cells[1]).group(1))
 assert rates=={6:4.,9:3.5,12:3.5,18:3.5,24:3.5}
 assert '10,000' in schedule and re.search(r'ADB every month',schedule,re.I)
 bdo=next(n['payload'] for n in nodes if n['kind']=='BANK' and n['payload']['Bank ID']=='SB-006')
 base=bdo['BSP Registration Evidence URL'].split('?')[0]
 try:
  bsp=fetch(bdo['BSP Registration Evidence URL'],'bdo_network_bsp_record')
 except Exception as exc:
  if '403' not in str(exc):raise
  archived=next((f,h) for f,h in next(n for n in nodes if n['kind']=='BANK' and n['payload']['Bank ID']=='SB-006')['sources'].items() if f.endswith('.jsonbody'))
  assert sha(APP/archived[0])==archived[1]
  bsp={'URL':bdo['BSP Registration Evidence URL'],'Archive File':archived[0],'Archive SHA256':archived[1],'Recheck Status':'HTTP 403; preserved previously captured official BSP institution record. No new classification inferred.','Prior Access Date':bdo['Prior Scope Access Date']}
  write(ROOT/'evidence/bdo_network_bsp_record.json',bsp)
 raw=read(APP/bsp['Archive File']);records=[r for r in raw.get('value',raw.get('d',{}).get('results',[])) if r['Id']==bdo['BSP Institution ID']]
 assert len(records)==1 and str(records[0]['InstitutionTypeID2'])=='10'
 canonical={r['bank_id']:r for r in read(APP/'database/services_products_phase10/raw/sb_bank_identities.json')}
 assert canonical['SB-006']['bank_classification']=='Thrift Bank'
 holds={'PRD-0281':'Owner HOLD: product-specific eligibility not established; travel-insurance age text was not eligibility.',
        'PRD-0604':'Owner HOLD: existing SVC_SAVINGS category contradicts explicit Time Deposit product; proposed SVC_TIME_DEPOSIT correction needs final approval.'}
 corrections=[];metro=[]
 # Explicit bounded evidence selectors: no shared navigation/help centre or serialized metadata.
 rules={
 'PRD-0005':(r'Personal loan applicants must meet',r'How to Apply',r'How to Apply\?',r'Terms and Conditions'),
 'PRD-0345':(r'Must be a Filipino citizen',r'Account Opening Requirements',r'Only one \(1\) valid ID required',r'No branch visit required'),
 'PRD-0347':(r'Who can open a Metrobank Spark Savings Account\?',r'Is there an initial deposit',r'A parent or guardian must be present',r'Is there an initial deposit'),
 'PRD-0348':(r'This savings account is offered to young savers',r'PHP\s+Initial Deposit',r'How to get started',None),
 'PRD-0350':(r'Who can open a bank account for SSS pension benefits\?',r'What are the SSS pension bank account requirements',r'What are the SSS pension bank account requirements\?',r'How do I open'),
 'PRD-0351':(r'The Metrobank OFW Savings Account is tailored for Filipinos working abroad',r'Safe and convenient',r'Secure your savings and your future with a savings account for OFWs',None),
 'PRD-0354':(r'Before opening a time deposit account, you need a Metrobank account',r'Minimum deposit',r'Before opening a time deposit account, you need a Metrobank account',r'Minimum deposit'),
 'PRD-0356':(r'Here are the eligibility requirements for a Metrobank Home Loan',r'Filled-out and signed Metrobank Home Loan Application Form',r'Filled-out and signed Metrobank Home Loan Application Form',r'Frequently Asked Questions'),
 'PRD-0357':(r'Here are the eligibility requirements for a Metrobank Car Loan',r'Filled-out and signed Metrobank Car Loan Application Form',r'Filled-out and signed Metrobank Car Loan Application Form',r'How to Apply')
 }
 for pid,n in byprod.items():
  p=n['payload']
  if p['Bank ID']!='SB-023':continue
  text=bounded(APP/p['Archive File']);path=ROOT/'evidence'/(pid+'_product_body.txt');path.write_text(text,encoding='utf-8',newline='\n')
  if pid not in rules:
   holds[pid]='Bounded official product body provides application steps but no sufficiently explicit product-specific eligibility; shared Personal Loan/navigation text excluded.'
   metro.append({'Product ID':pid,'Disposition':'HOLD','Reason':holds[pid],'Product Body File':path.relative_to(APP).as_posix(),'Product Body SHA256':sha(path)})
   continue
  ep,ee,ap,ae=rules[pid];elig=segment(text,ep,ee);application=segment(text,ap,ae)
  if not elig or not application:raise RuntimeError('Required bounded evidence selector missing: '+pid)
  if any(x in elig+application for x in ['Am I eligible to apply for a Personal Loan?','navbar-search','web-assets.metrobank.com.ph','Go to Help center']):raise RuntimeError('Navigation contaminated product evidence')
  before={'Eligibility Requirements':p['Eligibility Requirements'],'Application Requirements':p['Application Requirements']}
  p['Eligibility Requirements']=elig;p['Application Requirements']=application
  p['Evidence Extraction Scope']='Rendered product body from actual h1 to related-content/help heading; scripts/navigation/header/footer/serialized metadata excluded.'
  if pid=='PRD-0347':p['Application Scope']='Branch opening; guardian presence for minors. Document list not independently disclosed in this bounded source; no generic ID list inferred.'
  if pid=='PRD-0354':
   p['Application Scope']='Existing Metrobank/eSavings settlement-account holder; branch placement only. No online eligibility or new-customer documents inferred.'
   p['Financial Publication Caveat']='Page has inconsistent early-withdrawal descriptions and indicative rates; none of those financial terms is approved by this product record.'
  change={'Decision ID':n['id'],'Product ID':pid,'Kind':'Product-specific evidence correction','Before':before,'After':{'Eligibility Requirements':elig,'Application Requirements':application},'Official Source URL':p['Official Source URL'],'Body File':path.relative_to(APP).as_posix(),'Body SHA256':sha(path),'Final Manifest Approval Required':True}
  corrections.append(change);metro.append({'Product ID':pid,'Disposition':'INCLUDE with bounded source/scope','Reason':'Product-specific eligibility and application statements found; review corrected excerpts in final manifest.','Product Body File':path.relative_to(APP).as_posix(),'Product Body SHA256':sha(path)})
 # Canonical enum representation; no new classification beyond the four explicitly approved corrections.
 class_targets={n['payload']['Bank ID']:n['payload']['Proposed Classification'] for n in nodes if n['kind']=='CLASSIFICATION'}
 for n in nodes:
  if n['kind']!='PROFILE':continue
  p=n['payload'];profile=p['Proposed Profile JSON'];bid=p['Bank ID'];target=class_targets.get(bid,canonical[bid]['bank_classification']);old=profile['classification']
  profile['classification']=target;profile['regulatory_classification_label']=old
  corrections.append({'Decision ID':n['id'],'Kind':'Classification-label normalization','Before':old,'After':target,'Reason':'Same regulatory class expressed using canonical bank-master label; original BSP label retained separately.','Final Manifest Approval Required':True})
 selected=[];excluded=[];approved_products={pid for pid in byprod if pid not in holds}
 for n in nodes:
  kind=n['kind'];p=n['payload'];pid=p.get('Product ID');reason=None
  if kind=='RATE_DATE':reason='Owner HOLD: separate Maya effective-date correction.'
  elif kind=='RATE' and p['Bank ID']=='SB-045':reason='Owner HOLD: Maya Savings interest-rate release.'
  elif kind=='PRODUCT' and pid in holds:reason=holds[pid]
  elif kind=='SERVICE':
   remaining=[pid for pid in p['Supporting Product IDs'] if pid in approved_products]
   if not remaining:reason='No remaining approved product dependency; service held.'
   elif remaining!=p['Supporting Product IDs']:
    before=copy.deepcopy(p['Supporting Product IDs']);p['Supporting Product IDs']=remaining
    first=byprod[remaining[0]]['payload']
    for k in ['Official Source URL','Source Evidence ID','Source Access UTC','Archive File','Archive SHA256','Fetch Result','Evidence Reuse']:p[k]=first.get(k)
    p['Evidence Sources']=[{k:byprod[x]['payload'].get(k) for k in ['Official Source URL','Archive File','Archive SHA256']} for x in remaining]
    corrections.append({'Decision ID':n['id'],'Kind':'Dependency/source narrowing','Before':before,'After':remaining,'Reason':'Held products removed; surviving approved product supplies primary service source.','Final Manifest Approval Required':True})
  if reason:
   excluded.append({'Decision ID':n['id'],'Kind':kind,'Product ID':pid,'Reason':reason});continue
  n['origin_node_sha256']=n.pop('sha256')
  n['sources']=dict(n['sources'])
  if p.get('Archive File'):n['sources'][p['Archive File']]=p['Archive SHA256']
  if kind=='RATE':
   n['sources'][tonik['Archive File']]=tonik['Archive SHA256']
   p['Schedule Rechecked']=tonik;p['Schedule Base Rates Confirmed']={str(k):v for k,v in rates.items()}
   before={k:p[k] for k in ['Amount Or Balance Tier','Conditions','Published Terms']}
   tier=json.loads(p['Amount Or Balance Tier']);conditions=json.loads(p['Conditions'])
   tenor=int(tier['Tenor'].split()[0]);assert float(p['Value'])==rates[tenor]
   # The current schedule establishes the rate/tenor and conditional bonus, not a TD balance cap.
   tier['Eligible_Balance_Cap']=None;tier['Eligible_Balance_Cap_Status']='Not established by approved rate schedule'
   conditions['Eligible_Balance_Cap']=None
   conditions['Conditions']='Published base annual rate for '+tier['Tenor']+'; additional 1% p.a. is conditional and excluded from numeric base rate.'
   conditions['Conditional_Bonus_Percent']=1
   conditions['Bonus_Eligibility']='Paid only at payout if a minimum PHP 10,000 average daily balance is maintained every month in the Tonik Savings Account throughout the tenor.'
   conditions['Verification_Scope']='Owner-approved published rate schedule; unsubstantiated prior balance cap excluded'
   p['Amount Or Balance Tier']=json.dumps(tier,separators=(',',':'));p['Conditions']=json.dumps(conditions,separators=(',',':'))
   p['Published Terms']=str(rates[tenor])+'% p.a. base; +1% p.a. conditional bonus only under the published savings-ADB condition.'
   p['Proposed Operational Value'].update({'Tier':p['Amount Or Balance Tier'],'Conditions':p['Conditions'],'Published Terms':p['Published Terms']})
   n['changes'].update({'tier':p['Amount Or Balance Tier'],'conditions':p['Conditions']})
   corrections.append({'Decision ID':n['id'],'Kind':'Tonik schedule scope correction','Before':before,'After':{k:p[k] for k in before},'Reason':'Current approved schedule does not establish copied PHP 100,000 cap; numeric base unchanged, published conditional bonus distinguished. Original values remain in original manifest/staging.','Official Source URL':tonik['URL'],'Final Manifest Approval Required':True})
   for k in ['Official Source URL','Archive File','Archive SHA256','Source Access UTC']:
    p[k]={'Official Source URL':tonik['URL'],'Archive File':tonik['Archive File'],'Archive SHA256':tonik['Archive SHA256'],'Source Access UTC':tonik['Access UTC']}[k]
  n['approval']={'decision':'Approve','reviewer':REVIEWER,'review_date':REVIEW_DATE.isoformat(),
   'valid_until':(REVIEW_DATE+datetime.timedelta(days=7 if kind=='RATE' else 30)).isoformat() if kind in ['BANK','PROFILE','PRODUCT','SERVICE','RATE'] else None,
   'origin':'GENUINE_OWNER_SCOPE_REVIEW','record_specific_scope':n['id'],'final_deployment_permission':False,
   'source':'Owner approved G1-G8 with named exceptions; separately supplied actual review date 2026-11-29.'}
  n['sha256']=jhash(n);selected.append(n)
 final={'stage':1,'original_reviewed_package_sha256':ORIGINAL,'reviewer':REVIEWER,'actual_completed_review_date':REVIEW_DATE.isoformat(),'nodes':selected,
  'excluded_supported_records':excluded,'previously_unsupported_scopes_remain_pending':158,'material_changes_for_final_approval':corrections,
  'held_correction_proposals':[{'Product ID':'PRD-0604','Proposed Category':'SVC_TIME_DEPOSIT','Existing Category':'SVC_SAVINGS','Status':'HOLD; not included in executable release','Source':byprod['PRD-0604']['payload']['Official Source URL']}],
  'bdo_network_classification_reconciliation':{'bank_id':'SB-006','canonical_class':'Thrift Bank','current_bsp_subtype':records[0]['InstitutionTypeID2'],'current_bsp_title':records[0]['Title'],'evidence':bsp,'canonical_class_changed':False,'historical_legal_name_annotation_preserved':canonical['SB-006']['legal_name']},
  'tonik_schedule_applicable':True,'tonik_recheck':tonik,'operational_counts':dict(__import__('collections').Counter(n['kind'] for n in selected)),
  'genuine_owner_review_recorded':True,'final_deployment_approval':False,'schema_changes':False,'live_writes_executed':False}
 final['manifest_sha256']=jhash(final)
 write(ROOT/'FINAL_APPROVED_RELEASE_MANIFEST.json',final);write(ROOT/'METROBANK_SCOPED_EVIDENCE_REVIEW.json',metro)
 write(ROOT/'OWNER_DECISIONS.json',{'reviewer':REVIEWER,'review_date':str(REVIEW_DATE),'date_provenance':'Actual user answer: 2026-11-29','group_scope':'G1-G8 conditionally approved with stated exceptions; G9 HOLD; Maya rate HOLD','validity_days':{'G1-G4':30,'Tonik G5':7},'record_specific_approved_ids':[n['id'] for n in selected],'holds':excluded,'deployment_authorization':False})
 print(json.dumps({'Selected':len(selected),'Counts':final['operational_counts'],'Held':len(excluded),'ProductsHeld':holds,'MaterialChanges':len(corrections),'Manifest':final['manifest_sha256']}))
if __name__=='__main__':main()
