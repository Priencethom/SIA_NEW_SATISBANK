"""Phase 10A targeted public-evidence datasets. Outputs are proposals; no live writes."""
import collections,csv,datetime,hashlib,json,re,shutil,sys
from pathlib import Path
from bs4 import BeautifulSoup
APP=Path(__file__).resolve().parents[3];OUT=APP/'database/services_products_phase10a';P10=APP/'database/services_products_phase10'
sys.path.insert(0,str(P10/'scripts'))
import evidence_audit as old
ASOF=old.ASOF
PRIORITY={'SB-'+str(n).zfill(3) for n in [4,6,7,9,11,13,16,18,21,22,23,29,31,44,45,46,47,49]}
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def write(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf-8',newline='\n')
def save(n,rs):
 write(OUT/'cleaned'/(n+'.json'),rs)
 headers=list(dict.fromkeys(k for r in rs for k in r)) or ['Status']
 with (OUT/'cleaned'/(n+'.csv')).open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=headers,lineterminator='\n');w.writeheader()
  w.writerows({k:'' if r.get(k) is None else json.dumps(r[k],ensure_ascii=False,default=str) if isinstance(r[k],(list,dict)) else r[k] for k in headers} for r in rs)
def text(url):
 r=SOURCES.get(url,{})
 return (APP/r['Text_File']).read_text(encoding='utf-8') if r.get('Text_File') else ''
def sf(url):
 r=SOURCES.get(url,{})
 return {'Official Source URL':url,'Source Evidence ID':r.get('Evidence_ID'),'Source Access UTC':r.get('Access_UTC'),'Archive File':r.get('Archive_File'),'Archive SHA256':r.get('Archive_SHA256'),'Fetch Result':r.get('Fetch_Result'),'Evidence Reuse':r.get('Reuse')}
def norm(s):return re.sub(r'[^a-z0-9]','',str(s).casefold().replace('&','and'))
def simple(s):
 s=re.sub(r'\b(?:incorporated|inc|corporation|corp|company|co)\b','',str(s),flags=re.I)
 return norm(s)
def context(s,pattern,before=120,after=900):
 m=re.search(pattern,s,re.I)
 return re.sub(r'\s+',' ',s[max(0,m.start()-before):m.end()+after]).strip() if m else None
def snippet(s,needle):
 n=simple(needle)
 # Match name on a physical PDF line first, preserving page/row locator and address context.
 page=0
 for ln in s.splitlines():
  if ln.startswith('PAGE '):
   try:page=int(ln.split()[1])
   except ValueError:pass
  if n and len(n)>=7 and n in simple(ln):return {'Matched Name':needle,'Evidence Summary':ln.strip(),'Page':page}
 return None
def review_fields():
 return {'Reviewer Approval':None,'Reviewer Identity':None,'Actual Verification Date':None,'Proposed Valid From':None,'Proposed Valid Until':None,'Validity Approval':None,'Reviewer Remarks':None,'Evidence Status':'CORROBORATED','Evidence Review Status':'HUMAN_APPROVAL_PENDING','Actual Operational Eligibility':False,'Actual Recommendation Eligibility':False}
SOURCES={r['URL']:r for r in read(OUT/'evidence/SOURCE_RESULTS.json')}
BSPURL=read(P10/'cleaned/classification_review.json')[0]['Current BSP Source URL']
INSTAPAY='https://www.bsp.gov.ph/PaymentAndSettlement/Instapay%20Participants.pdf?grab_external=true'
PESONET='https://www.bsp.gov.ph/PaymentAndSettlement/PESONet%20Participants.pdf'
TREASURY='https://www.treasury.gov.ph/wp-content/uploads/2026/11/11.19.2026-RDB-3-FAQs.pdf'
PANG='https://www.pangasinanbank.com/1997-2/'
FAQ='https://tonikbank.com/faq/accounts';APPFAQ='https://tonikbank.com/faq/tonik-app'
TONIKFEES='https://tonikbank.com/fees-and-charges/'
MAYPDF='https://www.maybank.com.ph/iwov-resources/maybank-ph/img/ph/en/announcements/2026_MAYBANK_Online%20Time%20Deposit%20Account%20via%20Maybank2u%20PH_v3.pdf'
EW='https://www.eastwestbanker.com/help-and-support-center/deposit/interest-rates'
LOG=[]
def log(kind,identifier,url,claim,missing=None):
 LOG.append({'Entity Type':kind,'Relevant Bank or Product ID':identifier,'Supported Claim':claim,'Missing Information':missing,'Verification Limitation':'Source-supported proposal only; no actual human approval or operational validity assigned',**sf(url)})
def banks():
 matches={r['Bank ID']:r for r in read(P10/'cleaned/bank_identity_review.json')}
 raw=read(APP/SOURCES[BSPURL]['Archive_File']);raw=raw.get('value',raw.get('d',{}).get('results',[]))
 byid={r['Id']:r for r in raw}
 with (APP/'database/phase9/phase9a/bank_identity_verification.csv').open(encoding='utf-8-sig',newline='') as f:prior={r['canonical_bank_id']:r for r in csv.DictReader(f)}
 prior_sources={}
 with (APP/'database/phase9/phase9a/official_source_registry.csv').open(encoding='utf-8-sig',newline='') as f:prior_sources={r['source_id']:r for r in csv.DictReader(f)}
 extras={'SB-006':['BDO Network Bank'],'SB-009':['Bank of the Philippine Islands'],'SB-021':['Malayan Savings Bank'],'SB-023':['Metropolitan Bank and Trust Company'],'SB-027':['Philippine Trust Company'],'SB-029':['Philippine Savings Bank'],'SB-031':['Rizal Commercial Banking Corporation'],'SB-030':['Queen City Development Bank'],'SB-037':['Rural Bank of Bolinao'],'SB-038':['Rural Bank of Central Pangasinan'],'SB-039':['Rural Bank of Mangaldan'],'SB-040':['Rural Bank of Rosario (La Union)','Rural Bank of Rosario (LU)'],'SB-044':['GoTyme Bank'],'SB-048':['UnionDigital Bank']}
 rows=[]
 for bid,b in old.BANKS.items():
  reg=matches[bid];inst=byid[reg['BSP Institution ID']]
  aliases=list(dict.fromkeys([reg['BSP Official Name']]+extras.get(bid,[])))
  # Legal-name prefix before a business alias remains traceable to the current BSP title.
  base=re.split(r'\s*\((?:doing|formerly|a rural|a thrift)',reg['BSP Official Name'],flags=re.I)[0]
  aliases.append(base)
  pay=[]
  for url in [INSTAPAY,PESONET]:
   found=next((s for alias in aliases if (s:=snippet(text(url),alias))),None)
   if found:pay.append({'URL':url,**found})
  pdic=[]
  for url in SOURCES:
   if 'pdic.gov.ph/files/BSDStats/' not in url:continue
   found=next((s for alias in aliases if (s:=snippet(text(url),alias))),None)
   if found:pdic.append({'URL':url,**found})
  opurl=pay[0]['URL'] if pay else None;opsummary=pay[0]['Evidence Summary'] if pay else None;opdate='2026-10-31' if pay else None
  if bid=='SB-046' and 'Overseas Filipino Bank' in text(TREASURY):
   opurl=TREASURY;opsummary=context(text(TREASURY),'How to Invest via Overseas Filipino Bank',0,1000);opdate='2026-11-17'
  if bid=='SB-024' and '2026' in text(PANG) and ('October' in text(PANG) or 'Oct 05, 2026' in text(PANG) or 'Oktubre' in text(PANG)):
   opurl=PANG;opsummary=context(text(PANG),'PDIC',100,900);opdate='2026-10-05'
  supported=bool(opurl and datetime.date.fromisoformat(opdate)<=ASOF and (ASOF-datetime.date.fromisoformat(opdate)).days<=90)
  web=inst.get('Website') or prior[bid].get('official_website') or None
  if isinstance(web,dict):web=web.get('Url')
  if web and str(web).strip().lower() in {'none','n/a','na','not applicable','not available'}:web=None
  r={'Bank ID':bid,'Canonical Bank Name':b['official_name'],'Canonical Legal Name':b['legal_name'],'Priority':bid in PRIORITY,
   'BSP Official Name':reg['BSP Official Name'],'BSP Institution ID':reg['BSP Institution ID'],'Canonical Classification':b['bank_classification'],'Current BSP Classification':reg['BSP Classification'],
   'Regulatory Listing':'Current BSP record matched','Regulator Record Modified (not effective date)':reg['Record Modified'],'BSP Registration Evidence URL':BSPURL,
   'Official Website As Attributed':web,'Website Attribution Caveat':'BSP-listed or prior bank-owned attribution; domain ownership/redirects not inferred from name similarity',
   'Operating Evidence Supported':supported,'Proposed Operating Status':'CONFIRMED_ACTIVE' if supported else 'UNKNOWN',
   'Operating Evidence As Of':opdate,'Operating Evidence Summary':opsummary,'Operating Source URL':opurl,
   'Operating Page':pay[0]['Page'] if pay and opurl==pay[0]['URL'] else None,
   'InstaPay Participation':any(x['URL']==INSTAPAY for x in pay),'PESONet Participation':any(x['URL']==PESONET for x in pay),
   'PDIC Listed Evidence':bool(pdic),'PDIC Directory As Of':'2026-04-15' if pdic else None,'PDIC Evidence':pdic,
   'PDIC Caveat':'Dated insured-bank listing only; not a present-day solvency guarantee or proof of branch operation',
   'Pangasinan Presence':prior[bid]['pangasinan_presence_status'],'Pangasinan Evidence Notes':prior[bid]['pangasinan_observation'],
   'Prior Pangasinan Source IDs':prior[bid]['pangasinan_source_ids'],'Prior Scope Access Date':prior[bid]['source_access_date'],
   'Geographic Scope':'National bank activity; Pangasinan business/branch listing retained separately; active local branch and product offering not established',
   'Review Status':'Ready for Human Review' if supported else 'Requires Additional Evidence',
   'Conditional Operational Eligibility':supported,'Missing Requirements':'Actual human approval, scope-specific VERIFIED evidence, verified-on/valid-until decision; explicit canonical operating-status update approval required by composite FK'+(' | Fresh dated banking activity' if not supported else ''),
   'Classification Correction Pending':bid in {'SB-002','SB-004','SB-016','SB-027'},'Live Record Changed':False,
   **sf(opurl or BSPURL),**review_fields()}
  rows.append(r);log('BANK_IDENTITY',bid,BSPURL,reg['BSP Official Name']+'; '+reg['BSP Classification'])
  if supported:log('BANK_OPERATION',bid,opurl,opsummary,'Human decision and approved operational validity horizon')
  for x in pdic:log('PDIC_MEMBERSHIP',bid,x['URL'],x['Evidence Summary'],'Directory dated 15 April 2026; current operating/branch status separate')
 return rows
def requirements(pid,url):
 cs=old.PUBLISHED_BY[pid];vals={}
 for attr in ['ELIGIBILITY','DOCUMENTARY_REQUIREMENTS','PRODUCT_DESCRIPTION','OFFICIAL_PRODUCT_NAME']:
  selected=[c for c in cs if c['Attribute']==attr and old.claim_fresh_support(c['Record_ID'])[0]]
  vals[attr]=' | '.join(dict.fromkeys(c.get('Standardized_Text') or c.get('Raw_Value') or old.claim_context(c['Record_ID']) for c in selected)) or None
 page=old.owned_page_text(pid)
 if not vals['ELIGIBILITY']:vals['ELIGIBILITY']=context(page,r'eligibility|who can apply|years old|filipino citizen|eligible|personnel of|Department of Education',150,950)
 if not vals['DOCUMENTARY_REQUIREMENTS']:vals['DOCUMENTARY_REQUIREMENTS']=context(page,r'documentary requirements|valid (?:government.issued )?id|passport|application form|payslip',150,1100)
 if not vals['PRODUCT_DESCRIPTION']:
  name=old.PRODUCTS[pid]['Official_Product_Name'];vals['PRODUCT_DESCRIPTION']=context(page,re.escape(name),0,1100) or context(text(url),re.escape(name),0,1100)
 return vals
def products(bankrows):
 br={r['Bank ID']:r for r in bankrows};ready=[r for r in read(P10/'cleaned/candidates.json') if r['Entity Type']=='PRODUCT' and r['Candidate Status']=='Ready for Review']
 selected=[r['Product ID'] for r in ready]+['PRD-0036','PRD-0704','PRD-0563','PRD-0565','PRD-0327']
 original={r['Product ID']:r for r in ready};maps={r['Product ID']:r for r in read(P10/'cleaned/mapping_review.json')}
 result=[]
 for pid in selected:
  product=old.LIVE_PRODUCTS[pid];v=old.VERSIONS.get(pid,{});prior=original.get(pid);url=prior['Official Source URL'] if prior else old.product_url(pid)[0]
  req=requirements(pid,url);new=pid not in original;missing=[]
  category=prior.get('Proposed Category ID') if prior else v.get('service_id') or product['service_id'] or maps.get(pid,{}).get('Proposed Category ID')
  official=v.get('official_product_name') or product['product_name'];factual=bool(prior)
  supp=[]
  if pid in {'PRD-0036','PRD-0704'}:
   url=old.product_url(pid)[0];supp=[FAQ,APPFAQ]
   req['ELIGIBILITY']=context(text(APPFAQ),'Who can register as a Tonik user',0,560)
   req['DOCUMENTARY_REQUIREMENTS']=context(text(APPFAQ),'How do I register',0,500)
   if pid=='PRD-0036':req['DOCUMENTARY_REQUIREMENTS']+=' | '+context(text(FAQ),'How will I know if I.m eligible to open a Time Deposit',0,600)
   req['PRODUCT_DESCRIPTION']=context(old.owned_page_text(pid),r'Time Deposit|Tonik Account',0,1300) or context(text(url),r'Time Deposit|Tonik Account',0,1300);factual=True
  if pid in {'PRD-0563','PRD-0565'}:
   url=MAYPDF;req['ELIGIBILITY']=context(text(url),'Who can open a Time Deposit Account',0,950)
   req['DOCUMENTARY_REQUIREMENTS']=None;req['PRODUCT_DESCRIPTION']=context(text(url),'What Time Deposit Accounts Can I Open Online',0,2300)
   official='Classic TD (PHP)' if pid=='PRD-0563' else 'ADDvantage Flex (PHP)'
   missing.append('Separate documentary requirements not explicitly stated; confirm existing-customer in-app application scope before release')
  if pid=='PRD-0327':
   url=EW;req['PRODUCT_DESCRIPTION']=context(text(url),'Peso Time Deposit',0,1600)
   req['ELIGIBILITY']=None;req['DOCUMENTARY_REQUIREMENTS']=None;missing.append('Product-specific TD customer eligibility and application documents')
  if not category:missing.append('Supported canonical service category')
  if not req['ELIGIBILITY']:missing.append('Customer eligibility evidence')
  if not req['DOCUMENTARY_REQUIREMENTS']:missing.append('Scoped application/documentary requirements')
  factual=factual and not missing
  conditional=factual and br[product['bank_id']]['Operating Evidence Supported']
  cat_approval=pid in maps and bool(maps[pid]['Proposed Category ID'])
  r={'Product ID':pid,'Bank ID':product['bank_id'],'Canonical Bank Name':br[product['bank_id']]['Canonical Bank Name'],
   'Canonical Product Name':product['product_name'],'Official Product Name':official,'Service Category ID':category,'Service Category':old.TAX.get(category,{}).get('service_name'),
   'Specific Subtype':old.PRODUCTS[pid].get('Service_Category'),
   'Loan Amount Disclosure':' | '.join(c.get('Standardized_Text') or c.get('Raw_Value') or '' for c in old.PUBLISHED_BY[pid] if c['Attribute'] in {'LOAN_AMOUNT','MINIMUM_LOAN_AMOUNT','MAXIMUM_LOAN_AMOUNT'} and old.claim_fresh_support(c['Record_ID'])[0]) or None,
   'Loan Term Disclosure':' | '.join(c.get('Standardized_Text') or c.get('Raw_Value') or '' for c in old.PUBLISHED_BY[pid] if c['Attribute'] in {'LOAN_TERM','LOAN_TENOR'} and old.claim_fresh_support(c['Record_ID'])[0]) or None,
   'Source Stage ID':product['stage_id'],'Publication Version Stage ID':v.get('stage_id'),
   'Product Description':req['PRODUCT_DESCRIPTION'],'Eligibility Requirements':req['ELIGIBILITY'],'Application Requirements':req['DOCUMENTARY_REQUIREMENTS'],
   'Product Availability':'Official named product published; individual account approval, branch availability and pricing conditions remain applicable',
   'Geographic Scope':'National/digital publication; no confirmed Pangasinan-specific product or active local branch claim',
   'Additional Evidence URLs':supp,'Supplemental Evidence':[sf(u) for u in supp],
   'Previous Phase10 Human Review Ready':pid in original,'New Targeted Product Package':new,'Source Terms Supported':factual,
   'Category Mapping Approval Required':cat_approval,'Application Scope':'Existing-customer online TD placement only; new-account documentation remains unspecified' if pid in {'PRD-0563','PRD-0565'} else 'As explicitly documented in linked product/eligibility source',
   'Review Status':'Ready for Human Review' if factual else 'Requires Additional Evidence',
   'Conditional Operational Eligibility':conditional,'Bank Parent Supported':br[product['bank_id']]['Operating Evidence Supported'],
   'Missing Requirements':' | '.join(missing+([] if br[product['bank_id']]['Operating Evidence Supported'] else ['Fresh supported operating-bank parent'])+['Record-specific human approval and scoped VERIFIED evidence; approved verification/validity horizon']+(['Approve existing-category mapping proposal'] if cat_approval else [])),
   'Proposed Decision':'Review exact product/eligibility/application evidence; no financial rate or fee verified by this product review',
   **sf(url),**review_fields()}
  if str(r['Specific Subtype']).startswith('LOAN'):
   page=old.owned_page_text(pid)
   if not r['Loan Amount Disclosure']:r['Loan Amount Disclosure']=context(page,r'loanable amount|maximum loan amount|loan amount|borrow up to|maximum of (?:PHP|P|\u20b1)',100,700)
   if not r['Loan Term Disclosure']:r['Loan Term Disclosure']=context(page,r'(?:loan|repayment|payment|maximum) (?:term|tenor|period)|(?:payable|repayable).{0,80}(?:months|years)',100,600)
   r['Loan Interest Disclosure As Published']=context(page,r'interest rate|add.on rate|effective interest rate|monthly rate',80,650)
  result.append(r);log('PRODUCT',pid,url,(req['PRODUCT_DESCRIPTION'] or official)[:1400],r['Missing Requirements'])
  for u in supp:log('PRODUCT_REQUIREMENTS',pid,u,(req['ELIGIBILITY'] or '')+' | '+(req['DOCUMENTARY_REQUIREMENTS'] or ''),'Actual review pending')
 return result
def financial(products,bankrows):
 selected={r['Product ID'] for r in products};priority={r['Bank ID'] for r in bankrows if r['Priority']};productby={r['Product ID']:r for r in products}
 rates=[];fees=[]
 for kind,name,out in [('RATE','interest_rates',rates),('FEE','fees_balances',fees)]:
  for r in read(P10/'cleaned'/(name+'.json')):
   if not r['Scoped Current Value Supported']:continue
   if r['product_id'] not in selected and not (kind=='FEE' and r['bank_id'] in priority and r['Product Mapping Not Applicable']):continue
   if r['Phase10 Status'] in {'Conflicting Information','Historical','Expired','Rejected'}:continue
   value=r.get('annual_rate') if kind=='RATE' and r['rate_period']=='ANNUAL' else r.get('monthly_rate') if kind=='RATE' else r.get('fee_amount')
   parent=productby.get(r['product_id']);ready=r['Phase10 Status']=='Ready for Review';mapped=bool(r['product_id']) or r['Product Mapping Not Applicable']
   row={'Record ID':r['Record ID'],'Entity Type':kind,'Bank ID':r['bank_id'],'Product ID':r['product_id'],'Product Name':parent['Official Product Name'] if parent else old.LIVE_PRODUCTS.get(r['product_id'],{}).get('product_name'),
    'Source Stage ID':r['stage_id'],'Value':value,'Currency':r['currency'],'Rate Period':r.get('rate_period'),'Rate Unit':r.get('rate_unit'),'Rate Type':r.get('rate_type_raw'),
    'Amount Or Balance Tier':r.get('tier_raw'),'Opening Deposit':r.get('initial_deposit'),'Maintaining Balance':r.get('maintaining_balance'),'Minimum Balance To Earn Interest':r.get('balance_to_earn_interest'),
    'Published Terms':r.get('published_rate_raw') or r.get('fee_schedule_raw'),'Conditions':r['conditions_raw'],'Fee Type':r.get('fee_category_raw'),'Frequency':r.get('frequency_raw'),
    'Stored Effective Date':r['Stored Effective Date'],'Supported Effective Date':r['Verified Effective Date'],'Supported Expiration Date':r['expiration_date'] if r['Effective Date Semantics Verified'] else None,
    'Date Scope':'Actual date semantics from bounded current claim, not source access/as-of date' if r['Effective Date Semantics Verified'] else 'Stored date retained but not independently established as the effective date',
    'Current Published Evidence Supported':True,'Current Financial Validity Established':False,'Financial Release Fields Supported':ready,'Product Mapping Supported':mapped,'Comparison Scope':'Retain exact product, currency, period/basis, tier, tenor, conditions/channel and effective/expiry dates. No implicit annualization.',
    'Review Status':'Ready for Human Review' if ready else 'Requires Additional Evidence',
    'Conditional Operational Eligibility':bool(ready and parent and parent['Conditional Operational Eligibility']),
    'Missing Requirements':r['Missing Requirements'],'Proposed Decision':'Review scoped financial disclosure only; missing dates/basis cannot be supplied by reviewer assumption',
    **sf(r['Official Source URL']),**review_fields()}
   out.append(row);log(kind,r['Record ID'],r['Official Source URL'],row['Published Terms'],row['Missing Requirements'])
 # Targeted Maya base-rate adjudication: explicit starting date plus current bank amount; never use the wallet as the banking identity.
 mayaurl='https://www.maya.ph/stories/savings-account-and-time-deposit-account-how-to-maximize-your-use-of-each-type-of-banking-account'
 bankurl='https://www.mayabank.ph/savings/'
 native=next(r for r in old.TABLE['sb_stage_rates'] if r['rate_id']=='REC6-7A16C98A3AEA7FB7')
 assert 'starting May 1, 2026' in text(mayaurl) and '3% p.a.' in text(bankurl)
 maya={'Record ID':native['rate_id'],'Entity Type':'RATE','Bank ID':'SB-045','Product ID':'PRD-0032','Product Name':'Maya Savings','Source Stage ID':native['stage_id'],
  'Value':3.0,'Currency':'PHP','Currency Basis':'Maya Bank savings paragraph labels the deposit balance with the peso symbol; wallet currency definition is not reused',
  'Rate Period':'ANNUAL','Rate Unit':'PERCENTAGE_POINTS','Rate Type':'Regular base rate; conditional bonus excluded','Amount Or Balance Tier':'Total deposit balance; bonus balance cap is not a cap on the base rate',
  'Published Terms':'Maya Savings regular base 3% p.a.; official Maya product article explicitly says starting May 1, 2026, corroborated by current Maya Bank savings page',
  'Conditions':'Regular savings base only; gross interest; conditional bonus rates up to 15% are excluded from this record',
  'Stored Effective Date':native['effective_date'],'Supported Effective Date':'2026-05-01','Supported Expiration Date':None,
  'Effective Date Reconciliation':'Proposed correction: imported stored 2026-04-01 lacks effective-date proof; legacy RT-0339 and explicit official starting-May-1 wording support 2026-05-01. Retain both originals and require record-specific reviewer adjudication.',
  'Supporting Bank Source':sf(bankurl),'Current Published Evidence Supported':True,'Current Financial Validity Established':False,
  'Financial Release Fields Supported':True,'Product Mapping Supported':True,'Review Status':'Ready for Human Review',
  'Conditional Operational Eligibility':productby['PRD-0032']['Conditional Operational Eligibility'],
  'Comparison Scope':'Savings only; not comparable to a time-deposit tenor. Existing engine exact-descriptor/grouping rules remain unchanged.',
  'Missing Requirements':'Human source-authority/date-correction adjudication, scoped VERIFIED evidence, approved parent/source verification and validity horizons',
  'Proposed Decision':'Review the regular base-rate amount and date correction separately from promotional bonus rates. Maya Wallet is not the licensed bank identity.',
  **sf(mayaurl),**review_fields()}
 rates.append(maya);log('RATE',maya['Record ID'],mayaurl,maya['Published Terms'],maya['Missing Requirements']);log('RATE',maya['Record ID'],bankurl,'Current regular 3% p.a. amount and savings-specific peso balance scope','Date supplied by separately attributed official product article; not an invented current-day date')
 # New targeted published evidence; no new native stage IDs or fabricated term dates.
 def new(kind,bid,pid,field,value,unit,url,scope,period=None,tier=None,effective=None,expiry=None):
  rid='A10-'+kind+'-'+hashlib.sha256('|'.join([bid,pid or '',field,str(value),str(tier),url]).encode()).hexdigest()[:16].upper()
  r={'Record ID':rid,'Entity Type':kind,'Bank ID':bid,'Product ID':pid,'Product Name':old.LIVE_PRODUCTS[pid]['product_name'] if pid else None,'Source Stage ID':None,
   'Attribute':field,'Value':value,'Unit':unit,'Currency':'PHP' if unit in {'PHP','PERCENTAGE_POINTS'} else None,'Rate Period':period,'Rate Unit':unit if kind=='RATE' else None,
   'Rate Type':'Regular published gross rate' if kind=='RATE' else None,'Amount Or Balance Tier':tier,'Published Terms':scope,'Conditions':scope,
   'Supported Effective Date':effective,'Supported Expiration Date':expiry,'Date Scope':'No source date invented; date applies only to this bounded disclosure' if effective else 'Effective date not explicitly established for this field',
   'Current Published Evidence Supported':True,'Current Financial Validity Established':False,'Document Version (not effective date)':'February 2026' if url==MAYPDF else None,'Financial Release Fields Supported':False,'Product Mapping Supported':pid in old.LIVE_PRODUCTS,
   'Review Status':'Requires Additional Evidence','Conditional Operational Eligibility':False,
   'Comparison Scope':'Published research only. Existing recommendation engine requires exact cross-bank grouping and approved source/date/parent checks.',
   'Missing Requirements':'Exact scoped effective date/basis where absent; native staging FK preparation and actual human/source/validity approvals',
   'Proposed Decision':'Retain published terms for review; do not release or score until missing prerequisites are resolved',**sf(url),**review_fields()}
  (rates if kind=='RATE' else fees).append(r);log(kind,rid,url,scope,r['Missing Requirements'])
 # Directly label Maybank's published annual table; Feb2026 is document version, not effective date.
 for pid,terms in [('PRD-0563',[(31,.25),(60,.25),(90,1.625),(180,1.75),(360,1.75)]),('PRD-0565',[(12,.30),(24,2.50)])]:
  for tenor,value in terms:
   scope=f'Maybank existing-customer online placement: {tenor} '+('days' if pid=='PRD-0563' else 'months')+'; annual table; current pricing subject to confirmation; FAQ version February 2026 is not an effective date'
   new('RATE','SB-022',pid,'Interest Rate',value,'PERCENTAGE_POINTS',MAYPDF,scope,'ANNUAL',{'Term':tenor,'Term Unit':'DAYS' if pid=='PRD-0563' else 'MONTHS','Minimum Placement':25000 if pid=='PRD-0563' else 50000})
 # EastWest's explicit dated window is preserved. Do not infer the TD rate period from a withholding-tax p.a. footnote.
 soup=BeautifulSoup((APP/SOURCES[EW]['Archive_File']).read_bytes(),'html.parser');tables=soup.find_all('table')
 table=tables[4];trs=table.find_all('tr')
 data=[tr.get_text(' ',strip=True) for tr in trs]
 for tr in trs[1:3]:
  cells=[x.get_text(' ',strip=True) for x in tr.find_all(['td','th'])]
  if len(cells)!=7:continue
  for tenor,value in zip([30,60,90,180,270,360],cells[1:]):
   new('RATE','SB-016','PRD-0327','Interest Rate',float(value.rstrip('%')),'PERCENTAGE_POINTS',EW,
    'Peso TD dated November 24–December 1, 2026; exact tier '+cells[0]+f'; term {tenor} days. Annual/monthly basis requires explicit product-term confirmation; withholding-tax wording is not rate-period proof.',
    'UNKNOWN',{'Amount Range':cells[0],'Term Days':tenor},'2026-11-24','2026-12-01')
 # UNO's base and step-up p.a. rates are distinct tiers; the July5 footnote applies to card activation, not all rates.
 uno='https://www.uno.bank/savings-account/'
 utext=text(uno)
 for lo,hi,value in [(0,4999.99,3.0),(5000,4999999.99,3.5)]:
  needle='3.00%' if value==3 else '3.50%'
  if needle in utext:new('RATE','SB-049','PRD-0042','Regular tiered savings interest',value,'PERCENTAGE_POINTS',uno,
    'UNOready gross per annum on available end-of-day balance; tier as published. No explicit rate-effective date established; card-activation footnote is not reused.', 'ANNUAL',{'Min':lo,'Max':hi,'Balance':'Available end-of-day'})
 for field in ['Minimum Opening Deposit','Maintaining Balance']:
  new('FEE','SB-049','PRD-0042',field,0,'PHP',uno,'UNOready states no initial deposit and no maintaining balance. Virtual card activation deposit is a separate condition, not a fee or initial account-opening minimum.')
 new('FEE','SB-047','PRD-0036','Minimum TD Placement',5000,'PHP',FAQ,'Minimum one time deposit PHP5000; maximum PHP100000 per TD; verified-ID Tonik customer; no explicit financial effective date assigned to this amount')
 for pid,amt in [('PRD-0563',25000),('PRD-0565',50000)]:
  new('FEE','SB-022',pid,'Minimum Principal Placement',amt,'PHP',MAYPDF,'Existing-customer online TD minimum principal; not a charge and not an ordinary savings maintaining balance. Document version February2026; financial effective date not explicit.')
 new('FEE','SB-047','PRD-0704','Monthly Account Maintenance Charge',0,'PHP',TONIKFEES,'Published charge is waived; preserve waiver conditions and change rights. No explicit effective date is supplied.')
 return rates,fees
def services(products,bankrows):
 grouped=collections.defaultdict(list);banksby={r['Bank ID']:r for r in bankrows}
 for p in products:
  if p['Source Terms Supported'] and p['Service Category ID']:grouped[p['Bank ID'],p['Service Category ID']].append(p)
 rows=[]
 for (bid,svc),ps in grouped.items():
  stage=next((r['stage_id'] for r in old.TABLE['sb_stage_service_evidence'] if r['bank_id']==bid and r['service_id']==svc),None)
  r={'Record ID':'A10-SERVICE-'+bid+'-'+svc,'Entity Type':'SERVICE','Bank ID':bid,'Service ID':svc,'Service Name':old.TAX[svc].get('service_name'),
   'Source Stage ID':stage,'Proposed Availability':'Available','Supporting Product IDs':[p['Product ID'] for p in ps],
   'Evidence Summary':'Published named product evidence supports only the mapped service category; scope/eligibility remains product-specific','Geographic Scope':'National/digital publication only; active local branch and Pangasinan-specific offer not established',
   'Evidence Sources':[sf(p['Official Source URL']) for p in ps],
   'Review Status':'Ready for Human Review','Conditional Operational Eligibility':banksby[bid]['Operating Evidence Supported'] and stage is not None,
   'Missing Requirements':'Actual human/source/verification-validity approval; category proposals need explicit approval'+(' | Create authorized staged service parent before operational FK' if stage is None else ''),
   'Proposed Decision':'Review one consolidated bank/category assertion; retain every raw source claim',**sf(ps[0]['Official Source URL']),**review_fields()}
  rows.append(r);log('SERVICE',r['Record ID'],ps[0]['Official Source URL'],r['Evidence Summary'],r['Missing Requirements'])
 return rows
def recovery():
 search=read(OUT/'validation/LEGACY_FILE_SEARCH.json');match=next(r for r in search['Matches'] if r.get('File'))
 fp=APP/match['File'];dest=OUT/'evidence/recovered/official_evidence.json';dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(fp.read_bytes())
 source=read(dest);native=old.TABLE['sb_source_evidence'][:13]
 rows=[]
 for i,r in enumerate(native):
  row=source[r['source_row']-1] if 1<=r['source_row']<=len(source) else {}
  rows.append({'Native Evidence ID':r['evidence_id'],'Original Source File ID':r['source_file_id'],'Source Row':r['source_row'],
   'Original File Recovered':True,'Recorded SHA256 Matches':hashlib.sha256(dest.read_bytes()).hexdigest()==search['ExpectedSHA256'],
   'URL Matches':row.get('source_url')==r['source_url'],'Summary Matches':row.get('evidence_summary')==r['evidence_summary'],
   'Original Observation':row.get('verification_status'),'Current Native Status':r['verification_status'],'Historical Access Date':row.get('verification_date'),
   'Recovered From':match['File'],'Recovered Copy':dest.relative_to(APP).as_posix(),'Source URL':r['source_url'],
   'Disposition':'Exact original observation recovered; prior limitations and scope retained, no VERIFIED upgrade','Live Path Or Row Changed':False})
 return rows
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 bankrows=banks();prods=products(bankrows);rates,fees=financial(prods,bankrows);svc=services(prods,bankrows);recovered=recovery()
 mapping=read(P10/'cleaned/mapping_review.json')
 for r in mapping:
  r['Phase10A Review']='Reconfirmed existing source/name/purpose decision; preserve subtype and financial conditions; no live mapping applied'
  r['Review Status']='Ready for Human Review' if r['Proposed Category ID'] else 'Requires Additional Evidence'
  r.update(review_fields())
 classifications=read(P10/'cleaned/classification_review.json')
 for r in classifications:r.update({'Phase10A Decision':'Reconfirmed current BSP InstitutionTypeID2=2; proposed Universal Bank correction only',**review_fields()})
 profiles=[]
 for b in bankrows:
  pid='A10-PROFILE-'+b['Bank ID'];jsonvalue={'official_name':b['BSP Official Name'],'classification':b['Current BSP Classification'],'official_website':b['Official Website As Attributed'],'description':'BSP-listed '+b['BSP Official Name']+'; classification '+b['Current BSP Classification']+'. Regulatory description only; no customer rating or local-operation claim.'}
  profiles.append({'Record ID':pid,'Entity Type':'PROFILE','Bank ID':b['Bank ID'],'Source Stage ID':old.BANKS[b['Bank ID']]['stage_id'],'Proposed Profile JSON':jsonvalue,
   'Review Status':'Ready for Human Review','Conditional Operational Eligibility':b['Operating Evidence Supported'],
   'Missing Requirements':'Actual scoped profile evidence review; current operating-bank parent and approved verification/validity horizon',
   'Proposed Decision':'Review factual regulator-derived profile, not bank marketing or customer satisfaction',**sf(BSPURL),**review_fields()})
 cand=[]
 for entity,rs,key in [('BANK',bankrows,'Bank ID'),('PROFILE',profiles,'Record ID'),('PRODUCT',prods,'Product ID'),('SERVICE',svc,'Record ID'),('RATE',rates,'Record ID'),('FEE',fees,'Record ID')]:
  for r in rs:
   value=(r.get('Proposed Operating Status') if entity=='BANK' else r.get('Proposed Profile JSON') if entity=='PROFILE' else {'Name':r['Official Product Name'],'Category':r['Service Category ID'],'Description':r['Product Description'],'Eligibility':r['Eligibility Requirements'],'Application Requirements':r['Application Requirements'],'Loan Amount Disclosure':r.get('Loan Amount Disclosure'),'Loan Term Disclosure':r.get('Loan Term Disclosure')} if entity=='PRODUCT' else r.get('Proposed Availability') if entity=='SERVICE' else {'Value':r.get('Value'),'Unit':r.get('Unit') or r.get('Rate Unit'),'Currency':r.get('Currency'),'Published Terms':r['Published Terms'],'Conditions':r.get('Conditions'),'Tier':r.get('Amount Or Balance Tier'),'Effective Date':r.get('Supported Effective Date'),'Expiration Date':r.get('Supported Expiration Date'),'Rate Period':r.get('Rate Period')})
   cand.append({**r,'Candidate ID':'A10-'+entity+'-'+str(r[key]),'Entity Type':entity,'Proposed Operational Value':value,'Proposed Decision':r.get('Proposed Decision') or 'Review dated national operation evidence; independently approve reviewer/scope/validity and any canonical status change','Proposed Validity Period':None,'Actual Validity Approval':None,
    'Conditional Readiness Meaning':'Only if every record-specific human/source/date/category/status approval is genuinely supplied; not an automatic CORROBORATED promotion'})
 datasets={'bank_verification':bankrows,'profiles':profiles,'mapping_review':mapping,'classification_corrections':classifications,'products':prods,'rates':rates,'fees':fees,'services':svc,'candidates':cand,'legacy_recovery':recovered,'research_log':LOG}
 for n,rs in datasets.items():save(n,rs)
 summary={'date':str(ASOF),'banks_reviewed':len(bankrows),'priority_banks':18,'priority_operating_evidence_ready':sum(r['Priority'] and r['Operating Evidence Supported'] for r in bankrows),
  'operating_evidence_ready':sum(r['Operating Evidence Supported'] for r in bankrows),'pdic_membership_evidence_matches':sum(r['PDIC Listed Evidence'] for r in bankrows),
  'products_selected':len(prods),'products_human_review_ready':sum(r['Source Terms Supported'] for r in prods),'products_conditionally_ready':sum(r['Conditional Operational Eligibility'] for r in prods),
  'rates':len(rates),'rates_human_review_ready':sum(r['Review Status']=='Ready for Human Review' for r in rates),'rates_conditionally_ready':sum(r['Conditional Operational Eligibility'] for r in rates),
  'fees':len(fees),'fees_human_review_ready':sum(r['Review Status']=='Ready for Human Review' for r in fees),'fees_conditionally_ready':sum(r['Conditional Operational Eligibility'] for r in fees),
  'services':len(svc),'services_conditionally_ready':sum(r['Conditional Operational Eligibility'] for r in svc),
  'candidates':len(cand),'conditional_by_type':dict(collections.Counter(r['Entity Type'] for r in cand if r['Conditional Operational Eligibility'])),
  'actual_operational_eligible':0,'actual_recommendation_eligible':0,'category_proposals':sum(bool(r['Proposed Category ID']) for r in mapping),'mapping_confidence':dict(collections.Counter(r['Mapping Confidence'] for r in mapping)),
  'legacy_rows_recovered':len(recovered),'legacy_exact_reconciled':sum(r['URL Matches'] and r['Summary Matches'] and r['Recorded SHA256 Matches'] for r in recovered),
  'sources':len(SOURCES),'sources_reused':sum(r['Reuse'].startswith('UNCHANGED') for r in SOURCES.values()),'new_sources':sum(r['Reuse']=='NEW_OFFICIAL_CAPTURE' for r in SOURCES.values()),'source_parseable':sum(r.get('Fetch_Result')=='HTTP_200_PARSEABLE' for r in SOURCES.values()),
  'human_review_fields_filled':0,'live_writes':False,'next_phase_started':False}
 write(OUT/'cleaned/SUMMARY.json',summary);print(json.dumps(summary,ensure_ascii=False))
if __name__=='__main__':main()
