"""Read-only Phase7 reassessment; writes only new Phase_07_Validation artifacts."""
import ast,csv,hashlib,json,math,re,sqlite3,urllib.parse,zipfile,concurrent.futures
from collections import Counter,defaultdict
from datetime import date
from pathlib import Path
from openpyxl import Workbook,load_workbook
from openpyxl.styles import Font,PatternFill
from bs4 import BeautifulSoup
from evidence_phase07 import adequacy,product_identity,source_text,atomic_url,official,archive_ok,compact,norm,SOURCES,PRODUCTS,RAW,BANKS
ROOT=Path(__file__).resolve().parents[3];TAG='Phase_07_Validation';DATE='2026-11-29'
OUT=Path(__file__).parent;C=ROOT/'datasets/03_Cleaned_Data'/TAG;V=ROOT/'datasets/04_Verified_Data'/TAG;R=ROOT/'datasets/02_Raw_Extracted_Data'/TAG
P6=ROOT/'datasets/03_Cleaned_Data/Phase_06_Standardization'
def rd(p):return json.loads(p.read_text(encoding='utf-8'))
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
def hid(prefix,*args):return prefix+hashlib.sha256('|'.join(map(str,args)).encode()).hexdigest()[:16].upper()
def xlsx(p):
 w=load_workbook(p,read_only=True,data_only=True);d={}
 for s in w:
  it=iter(s.values);h=next(it);d[s.title]=[dict(zip(h,row)) for row in it]
 w.close();return d
phase1=xlsx(ROOT/'datasets/05_Validation_Reports/Phase_01_Audit/PHASE_01_DATASET_AUDIT.xlsx')
original=xlsx(ROOT/'datasets/E_Services & products.xlsx')
claims=rd(P6/'Claims_All.json');services=rd(P6/'Service_Availability.json');products=rd(P6/'Products.json')
mappings=rd(P6/'Product_Mappings.json');oldissues=rd(P6/'Prior_And_Scope_Issues.json')
rechecks=rd(ROOT/'datasets/01_Official_Sources'/TAG/'SOURCE_MANIFEST.json')
U={s['Requested_URL'].rstrip('/'):s for s in rechecks}
byproduct=defaultdict(list);bybank=defaultdict(list);byorig=defaultdict(list)
for r in claims:byproduct[r['Product_ID']].append(r);bybank[r['Bank_ID']].append(r);byorig[r['Original_Record_ID']].append(r)
# Independent regulatory codes are read from the preserved public BSP response, not the canonical classification.
reg=rd(ROOT/'database/phase9/phase9a/evidence/bsp_institutions_public.json')
codes=rd(ROOT/'database/phase9/phase9a/evidence/bsp_classification_codes.json')['response']['value']
code_map={str(int(c['Code'])):c['Title'].strip() for c in codes}
def classification(row):
 a=str(row.get('InstitutionTypeID'));b=str(row.get('InstitutionTypeID2'))
 if a=='1':return 'Universal Bank' if b=='2' else 'Commercial Bank' if b=='6' else 'Universal/Commercial unresolved'
 if a=='10':return 'Thrift Bank'
 if a=='11':return 'Cooperative Bank' if b=='13' else 'Rural Bank' if b=='12' else 'Rural/Cooperative unresolved'
 title=' '.join(code_map.get(str(row.get(k)),'') for k in ['InstitutionTypeID','InstitutionTypeID2','InstitutionTypeID3'])
 return 'Digital Bank' if 'digital' in title.lower() else 'Classification not established'
bankcheck=[]
for row in reg['selected_records']:
 bid=row['canonical_bank_id'];bc=classification(row);master=BANKS[bid]
 bankcheck.append({'Bank_ID':bid,'Canonical_Name':master['Canonical_Bank_Name'],'Canonical_Classification':master['Classification'],
 'Official_BSP_Title':row['Title'],'BSP_Institution_ID':row['Id'],'BSP_Classification':bc,'Classification_Result':'MATCH' if bc==master['Classification'] else 'MASTER_BSP_CLASSIFICATION_CONFLICT',
 'Identity_Result':'MATCHED_EXISTING_REVIEWED_REGULATORY_ID','BSP_Record_Modified':row['Modified'],'Archive_Access_Date':reg['access_date'],
 'Fresh_BSP_GET':'403_UNAVAILABLE','Source_URL':reg['source_url'],'Source_File':'database/phase9/phase9a/evidence/bsp_institutions_public.json',
 'Scope':'Regulatory identity/class only; not current service, branch or product proof','Action':'Preserve master; classification reconciliation requires approval' if bc!=master['Classification'] else 'No master mutation'})
identity={p['Product_ID']:product_identity(p['Product_ID']) for p in products}
evidence=[];reviewed=[];changes=[]
def hold(r):
 """Qualify prior documented conflicts by bank/product/field, not arbitrary similarity."""
 p=PRODUCTS.get(r['Product_ID'],{});label=p.get('Official_Product_Name','').lower();url=SOURCES[r['Source_Key']].get('Official_URL') or ''
 a=r['Attribute'];bid=r['Bank_ID']
 if bid in ['SB-028','SB-039'] and p.get('Service_Category')=='DEPOSIT_BASIC' and a=='MAINTAINING_BALANCE':return 'CONFLICTING','BANK_BDA_BALANCE_VS_REGULATORY_CATEGORY'
 if bid=='SB-028' and a=='FEE' and 'instapay' in str(r).lower():return 'CONFLICTING','PRODUCERS_BANK_VS_BSP_FEE_SCOPE_UNRESOLVED'
 if bid=='SB-034' and p.get('Service_Category')=='LOAN_MICROFINANCE' and a in ['INTEREST_RATE','FEE']:return 'CONFLICTING','RESPONSIVE_MICROFINANCE_TARIFF_DISAGREEMENT'
 if 'gmbank.com.ph/loan-details-housing' in url and a!='OFFICIAL_PRODUCT_NAME':return 'UNRESOLVED','COPIED_VEHICLE_BUSINESS_WORDING_IN_HOUSING_PAGE'
 if bid=='SB-019' and a=='DOCUMENTARY_REQUIREMENTS':return 'CONFLICTING','CONFLICTING_BANK_ACCOUNT_DOCUMENT_CHECKLISTS'
 if bid=='SB-022' and 'mp1' in label and a=='INTEREST_RATE':return 'CONFLICTING','MP1_DATED_AND_UNDATED_SCHEDULES_UNRESOLVED'
 if bid=='SB-011' and 'easi-funds personal' in label and a in ['ELIGIBILITY','DOCUMENTARY_REQUIREMENTS']:return 'UNRESOLVED','EMPLOYED_VS_SELF_EMPLOYED_ELIGIBILITY_INCONSISTENCY'
 return None,None
for i,r in enumerate(claims):
 ev=adequacy(r);state=r['Value_State'];reason='PRESERVED_DISPOSITION'
 if state=='UNVERIFIED':state='UNRESOLVED'
 forced,why=hold(r)
 if forced and r['Value_State'] in ['VERIFIED','CONFLICTING']:state=forced;reason=why
 elif r['Value_State']=='VERIFIED':
  if ev['Adequate_Traceable_Support']:state='VERIFIED';reason='OFFICIAL_SCOPED_VALUE_AND_IDENTITY_SUPPORTED'
  else:state='UNRESOLVED';reason=ev['Value_Support'] if not ev['Value_Support'].startswith('EXACT') else 'SOURCE_LOCATOR_IDENTITY_OR_AUTHORITY_GATE'
 if r['Expiration_Date'] and len(r['Expiration_Date'])==10 and r['Expiration_Date']<DATE:state='HISTORICAL';reason='EXPLICIT_EXPIRED_DATE'
 if r['Effective_Date'] and len(r['Effective_Date'])==10 and r['Effective_Date']>DATE:temporal='FUTURE_EFFECTIVE_NOT_CURRENTLY_APPLICABLE'
 else:temporal=r['Temporal_Status']
 ev['Phase7_Status']=state;ev['Decision_Reason']=reason;evidence.append(ev)
 rr=dict(r,Phase6_State=r['Value_State'],Phase7_Status=state,Phase7_Reason=reason,Phase7_Temporal_Status=temporal,
 Verification_Scope='PUBLISHED_CLAIM_ONLY_NOT_CURRENT_OFFER_CERTIFICATION',Import_Readiness='STAGING_ONLY_NOT_OPERATIONALLY_APPROVED')
 reviewed.append(rr)
 if state!=r['Value_State']:
  changes.append({'Record_ID':r['Record_ID'],'Before_Status':r['Value_State'],'After_Status':state,'Reason':reason,'Raw_Ref':r['Raw_Ref'],'Value_Changed':False})
 if (i+1)%1500==0:print('Evidence reviewed',i+1,flush=True)
EV={r['Record_ID']:r for r in evidence};RC={r['Record_ID']:r for r in reviewed}
RVbyprod=defaultdict(list);RVbybank=defaultdict(list)
for r in reviewed:RVbyprod[r['Product_ID']].append(r);RVbybank[r['Bank_ID']].append(r)
product_review=[]
for p in products:
 ok,why=identity[p['Product_ID']]
 avail='PUBLISHED_IDENTITY_ONLY_CURRENT_AVAILABILITY_NOT_CERTIFIED'
 if p['Bank_ID']=='SB-041' and p['Official_Product_Name'] in ['Gold Mastercard','Wave Mastercard']:avail='PUBLISHED_CURRENTLY_UNAVAILABLE_IN_PRIOR_CARD_INDEX'
 product_review.append(dict(p,Phase7_Identity_Result='SUPPORTED_PUBLISHED_IDENTITY' if ok else 'UNRESOLVED_IDENTITY',
 Identity_Reason=why,Availability_Assessment=avail,Current_Operation_Certified=False))
# Source URLs: syntax/authority/archive and live recheck status are separate dimensions.
urlreview=[]
for sk,s in SOURCES.items():
 u=s.get('Official_URL');fresh=U.get(str(u).rstrip('/'))
 urlreview.append({'Source_Key':sk,'Official_URL':u,'Atomic_URL':atomic_url(u),'Official_Domain_Recognized':official(u),
 'Archive_Hash_Valid':archive_ok(sk),'Previous_HTTP_Status':s['HTTP_Status'],'Fresh_HTTP_Status':fresh.get('HTTP_Status') if fresh else None,
 'Fresh_Capture_ID':fresh.get('Source_ID') if fresh else None,'Review_Mode':'FRESH_PUBLIC_GET' if fresh else 'ARCHIVED_EVIDENCE_REVIEW_NOT_FRESH_HTTP',
 'Content_Caution':'HTTP200 does not establish claim content, currency, product mapping or present availability'})
# Reinvestigate the known alias candidate by its two actual official accordion sections.
jump_source='P4|S4-181390D26788'
jp=ROOT/SOURCES[jump_source]['Archive_File'];soup=BeautifulSoup(jp.read_bytes(),'html.parser');jump=[]
for h in soup.find_all('h3'):
 if h.get_text(' ',strip=True) in ['Jumpstart','Jumpstart Savings']:
  section=h.find_parent('div',class_='accordion-item')
  jump.append({'Name':h.get_text(' ',strip=True),'Official_Section':section.get_text(' ',strip=True)})
assert len(jump)==2
dump(R/'JUMPSTART_DISTINCT_SECTIONS.json',jump)
duplicate_review=[{'Review_Group':rd(P6/'Product_Duplicate_Review.json')[0]['Review_Group'],'Result':'DISTINCT_PUBLISHED_SECTIONS_RETAINED',
 'Names':'Jumpstart; Jumpstart Savings','Source_Key':jump_source,'Evidence_File':(R/'JUMPSTART_DISTINCT_SECTIONS.json').relative_to(ROOT).as_posix(),
 'Decision':'Separate labelled instruments/balances; no product-ID merge or universal balance inferred'}]
# Every previous issue receives a distinct reassessment, including unresolved entries.
issue_review=[]
resolved_keys={
 'FICOnnect':'RESOLVED_SCOPE_EXCLUSION_NOT_BANKING_APP',
 'Co-branded issuer identity':'RESOLVED_ISSUER_SCOPE_SB023_NOT_SB029',
 'Personal Goals rates/cap':'QUALIFIED_DATED_MARGINAL_PROMOTION_REMAINS_DISTINCT',
 'Savings base rate date':'QUALIFIED_BASE3_PERCENT_SOURCE_DATE_OTHER_COPY_CONFLICT_RETAINED',
 'Own loan availability':'QUALIFIED_PLANNED_PARENT_BANK_REFERRAL_NOT_OWN_ACTIVE_LOAN',
 'Integration status':'QUALIFIED_PENDING_REGULATORY_APPROVAL_NOT_COMPLETED_MERGER',
 'Old promotion':'RESOLVED_EXPLICIT_OCTOBER_EXPIRY',
 'BSP issuer/rail/channel fees':'QUALIFIED_BANK_ISSUER_SCOPE_NO_FORCED_PRODUCT'}
for old in oldissues:
 bid=old.get('Bank_ID');pid=old.get('Product_ID');rv=RAW.get(old.get('Raw_Ref'),{})
 text=str(old.get('Topic'))+' '+str(old.get('Finding'))
 urls=re.findall(r'https?://[^\s"<>|]+',json.dumps(rv,ensure_ascii=False))
 ids=re.findall(r'(?:SRC-|S[45]-|S5-FAQ-)[A-Z0-9-]+',json.dumps(rv))
 urls.extend(s['Official_URL'] for s in SOURCES.values() if s['Original_Source_ID'] in ids and s.get('Official_URL'))
 fresh=[U[u.rstrip('.,)/')] for u in urls if u.rstrip('.,)/') in U]
 candidates=[r for r in (RVbyprod[pid] if pid else RVbybank[bid]) if r['Phase7_Status']=='VERIFIED' and not r['Duplicate_Of']]
 result='REASSESSED_UNRESOLVED_NO_AUTHORITATIVE_SCOPE_DATE_RESOLUTION'
 for token,status in resolved_keys.items():
  if token in text:result=status;break
 if any(s.get('HTTP_Status') not in [None,200] for s in fresh) and not result.startswith(('RESOLVED','QUALIFIED')):result='REASSESSED_SOURCE_UNAVAILABLE_NO_NONOFFER_INFERENCE'
 if 'Category Disclosure' in text:result='REASSESSED_CATEGORY_NOT_NAMED_PRODUCT'
 issue_review.append({'Issue_ID':old['Issue_ID'],'Cohort':'PHASE2_TO6_PRIOR_REGISTER','Bank_ID':bid,'Product_ID':pid,'Topic':old['Topic'],
 'Original_Finding':old['Finding'],'Reassessment':result,'Related_Verified_Record_Count':len(candidates),
 'Closure_Limit':'Related bank evidence does not close an issue about a different product, field, channel or date.',
 'Fresh_Source_IDs':'; '.join(s['Source_ID'] for s in fresh),'Prior_Raw_Ref':old.get('Raw_Ref'),'Review_Date':DATE})
# Reassess every Phase1 finding. Only explicit row/field evidence can close it.
MAP={(m['Dataset'],m['Original_Record_ID']):m for m in mappings}
dataset_map={'Interest Rates':'Original Interest Rates','Fees and Balances':'Original Fees and Balances','Loan Product Details':'Original Loan Details'}
for f in phase1['Missing_Field_Register']:
 bid=f['Bank_ID'];oid=f['Record_ID'];field=f['Field'];issue=f['Issue'];mp=MAP.get((dataset_map.get(f['Worksheet']),oid))
 candidates=[RC[r['Record_ID']] for r in byorig.get(oid,[]) if r['Record_ID'] in RC and (compact(field)==compact(r['Field']) or field=='Product ID')]
 candidates=[r for r in candidates if r['Phase7_Status']=='VERIFIED' and not r['Duplicate_Of']]
 if f['Scope']!='Current focus':status='REASSESSED_HISTORICAL_OR_CONTROL_REFERENCE_NOT_OPERATIONAL_CLOSURE'
 elif field=='Product ID' and mp and mp.get('Product_ID'):status='RESOLVED_STRUCTURAL_MAPPING_ONLY_VALUE_VERIFICATION_SEPARATE'
 elif candidates:status='SUPPORTED_SAME_RECORD_FIELD_REVIEW'
 elif field in ['Bank Name','Official Bank Name','Bank Category'] and bid in BANKS:status='STANDARDIZED_CANONICAL_LABEL_REGULATORY_DIFFERENCES_SEPARATE'
 else:status='REASSESSED_UNRESOLVED_NO_SAME_RECORD_FIELD_PROOF'
 issue_review.append({'Issue_ID':f['Finding_ID'],'Cohort':'PHASE1_FINDINGS','Bank_ID':bid,'Product_ID':mp.get('Product_ID') if mp else None,
 'Topic':field,'Original_Finding':issue,'Reassessment':status,'Related_Verified_Record_Count':len(candidates),
 'Closure_Limit':'Original raw finding retained; no bank-wide replacement for product-specific evidence.',
 'Fresh_Source_IDs':None,'Prior_Raw_Ref':f['Worksheet']+'!'+str(f['Excel_Row']),'Review_Date':DATE})
# All remaining mapping/conflict/duplicate groups are also independently itemized.
for m in rd(P6/'Unmapped_Product_Records.json'):
 pid=m.get('Product_ID')
 issue_review.append({'Issue_ID':m['Mapping_ID'],'Cohort':'UNMAPPED_PRODUCT_RECORDS','Bank_ID':m['Bank_ID'],'Product_ID':pid,
 'Topic':m['Original_Product_Name'],'Original_Finding':m['Mapping_Status'],'Reassessment':'REASSESSED_UNRESOLVED_NO_FORCED_PRODUCT',
 'Related_Verified_Record_Count':sum(r['Phase7_Status']=='VERIFIED' for r in RVbybank[m['Bank_ID']]),'Closure_Limit':'Bank-level or ambiguous variants cannot identify a specific original product.',
 'Fresh_Source_IDs':None,'Prior_Raw_Ref':m['Raw_Ref'],'Review_Date':DATE})
for cf in rd(P6/'Conflict_Register.json'):
 issue_review.append({'Issue_ID':cf['Conflict_Group'],'Cohort':'PHASE6_CONFLICT_GROUPS','Bank_ID':cf['Bank_ID'],'Product_ID':cf['Product_ID'],
 'Topic':cf['Attribute'],'Original_Finding':cf['Status'],'Reassessment':'REASSESSED_CONFLICT_RETAINED_WITH_CONTEXT',
 'Related_Verified_Record_Count':0,'Closure_Limit':cf['Decision'],'Fresh_Source_IDs':None,'Prior_Raw_Ref':None,'Review_Date':DATE})
issue_review.append({'Issue_ID':duplicate_review[0]['Review_Group'],'Cohort':'PRODUCT_DUPLICATE_GROUP','Bank_ID':'SB-009','Product_ID':None,
 'Topic':'Jumpstart/Jumpstart Savings','Original_Finding':'Possible duplicate identity','Reassessment':'RESOLVED_DISTINCT_PUBLISHED_VARIANTS_NO_MERGE',
 'Related_Verified_Record_Count':0,'Closure_Limit':'Different named sections and instruments retained; not proof of current eligibility','Fresh_Source_IDs':None,'Prior_Raw_Ref':None,'Review_Date':DATE})
new_gaps=[{'Gap_ID':'P7-CATALOG-UNO-EASY','Bank_ID':'SB-049','Official_Name':'#UNOeasy','Existing_Product_ID':None,
 'Finding':'Official FAQ names sales-finance loan not represented in Phase6 catalog; no invented product ID or completeness denominator.',
 'Source_URL':'https://www.uno.bank/FAQs/','Evidence_File':(R/'WEB_002_uno_fee_and_missing_product.txt').relative_to(ROOT).as_posix(),
 'Locator':'Official FAQ L1218–1267','Status':'CATALOG_COVERAGE_GAP_REQUIRES_PRODUCT_COLLECTION_AND_REVIEW'}]

for i,g in enumerate(phase1['Rate_Conflicts'],1):
 issue_review.append({'Issue_ID':'P1-RATE-GROUP-'+str(i),'Cohort':'PHASE1_RATE_CONFLICT_GROUPS','Bank_ID':g['Bank_ID'],'Product_ID':None,
 'Topic':g['Product'],'Original_Finding':g['Conclusion'],'Reassessment':'REASSESSED_UNRESOLVED_SCOPES_VALUES_RETAINED',
 'Related_Verified_Record_Count':0,'Closure_Limit':'Different date/basis/tier/currency evidence must be reconciled; no price selected from similarity',
 'Fresh_Source_IDs':None,'Prior_Raw_Ref':g['Record_IDs'],'Review_Date':DATE})
# Replay the Phase1 cell classifier exactly, without importing its write-producing module.
profile_text=next(r['Definition'] for r in phase1['Read_Me'] if r['Topic']=='Primary profiles')
profiles=json.loads(profile_text)
tree=ast.parse((ROOT/'datasets/05_Validation_Reports/Phase_01_Audit/audit_workbook.py').read_text(encoding='utf-8'))
chosen=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['text','urls','clean_url','state','known']]
ns={'re':re,'math':math,'urllib':urllib}
exec(compile(ast.Module(body=chosen,type_ignores=[]),'phase1_classifier','exec'),ns)
known=ns['known']
def subst(v,field=''):
 if isinstance(v,str) and v.upper() in ['NOT_DISCLOSED','NOT_ESTABLISHED','OTHER_UNCLASSIFIED','UNRESOLVED','UNKNOWN','NOT_APPLICABLE']:return False
 return bool(known(v,field))
def best(pid,attrs=None,fields=None):
 rs=RVbyprod.get(pid,[])
 rs=[r for r in rs if (not attrs or r['Attribute'] in attrs) and (not fields or compact(r['Field']) in {compact(f) for f in fields}) and subst(r['Raw_Value'],r['Field'])]
 rs.sort(key=lambda r:(r['Phase7_Status']=='VERIFIED',r['Phase'],not bool(r['Duplicate_Of'])),reverse=True)
 return rs[0] if rs else None
project=defaultdict(list);cell_support=[]
def projection(dataset,rowid,bid,vals,supported):
 project[dataset].append({'Record_ID':rowid,'Bank_ID':bid,**vals})
 for field in profiles[dataset]:
  val=vals.get(field);k=subst(val,field)
  cell_support.append({'Dataset':dataset,'Record_ID':rowid,'Bank_ID':bid,'Field':field,'Value':val,
  'Substantive':k,'Source_Supported':bool(k and supported.get(field))})
def put(vals,sup,k,value,supported=False):vals[k]=value;sup[k]=supported
service_lookup=defaultdict(list)
for s in services:service_lookup[(s['Bank_ID'],s['Service_Label'])].append(s)
service_cats={'Deposits':['DEPOSIT_'],'Loans':['LOAN_'],'Credit Cards':['CARD_CREDIT'],'Debit Cards':['CARD_DEBIT'],
 'Remittance':['SERVICE_REMITTANCE'],'Digital Banking':['SERVICE_DIGITAL'],'Mobile Banking':['SERVICE_DIGITAL'],'Online Banking':['SERVICE_DIGITAL'],
 'Trust and Investments':['INVESTMENT'],'Insurance':['INSURANCE'],'Microfinance':['LOAN_MICROFINANCE'],'Other Banking Services':['SERVICE_PAYMENT']}
loan_cats={'Personal Loan':['personal'],'Salary Loan':['salary'],'Pension Loan':['pension'],"Teacher's Loan":['teacher'],
 'Auto Loan':['auto','vehicle'],'Motorcycle Loan':['motorcycle'],'Housing or Home Loan':['housing','home loan'],'Secured Loan':['secured'],
 'Business Loan':['business','negosyo'],'Agricultural Loan':['agricultur'],'Microfinance Loan':['microfinance'],'OFW Loan':['ofw'],
 'SME Loan':['sme'],'Commercial Loan':['commercial'],'Educational Loan':['education'],'Emergency Loan':['emergency'],
 'Trade Finance':['trade'],'Credit Card Cash Installment':['cash installment']}
for dataset in ['Service Availability','Loan Types']:
 for old in original[dataset]:
  bid=old['Bank ID'];vals={f:old.get(f) for f in profiles[dataset]};sup={f:False for f in profiles[dataset]}
  ps=[p for p in products if p['Bank_ID']==bid and identity[p['Product_ID']][0] and p['Source_Phase']!='BASE']
  for field in profiles[dataset]:
   if field in ['Official Service Source URL','Official Source URL','Last Verification Date']:continue
   if dataset=='Service Availability':
    catkeys=service_cats.get(field,[])
    eligible=[p for p in ps if any(p['Service_Category'].startswith(k) for k in catkeys)]
    # A digital classification alone cannot prove mobile/online features.
    if field in ['Mobile Banking','Online Banking']:
     eligible=[p for p in eligible if any(r['Phase7_Status']=='VERIFIED' and r['Field']=='Mobile features' for r in RVbyprod[p['Product_ID']])]
   else:
    pats=loan_cats.get(field,[]);eligible=[p for p in ps if p['Service_Category'].startswith('LOAN_') and any(v in norm(p['Official_Product_Name']) for v in pats)]
   if eligible:put(vals,sup,field,'Published offering; eligibility and source date apply',True)
  if ps:
   source_url=SOURCES[ps[0]['Source_Key']]['Official_URL']
   put(vals,sup,'Official Service Source URL' if dataset=='Service Availability' else 'Official Source URL',source_url,True)
  put(vals,sup,'Last Verification Date',DATE,True)
  projection(dataset,bid,bid,vals,sup)

def product_values(p,loan=False):
 pid=p['Product_ID'];pr=RAW.get(p['Raw_Ref'],{});vals={};sup={};ident=identity[pid][0]
 metadata={'Service Type':p['Service_Category'],'Product Category':p['Original_Category'],'Official Product Name':p['Official_Product_Name'],
 'Loan Category':p['Original_Category'],'Official Loan Product Name':p['Official_Product_Name'],'Currency':p['Currency'],
 'Official Product URL':SOURCES[p['Source_Key']]['Official_URL'],'Official Source URL':SOURCES[p['Source_Key']]['Official_URL'],'Last Verification Date':DATE}
 for f,v in metadata.items():put(vals,sup,f,v,ident if f!='Last Verification Date' else True)
 for f in ['Product Description','Target Customer','Minimum Age','Application Method','Online Application Availability','Pangasinan Availability']:
  val=pr.get(f)
  if f=='Target Customer' and not val:val=pr.get('Customer_Type')
  put(vals,sup,f,val,False)
 selectors={
 'Eligibility Requirements':(['ELIGIBILITY'],None),'Eligibility':(['ELIGIBILITY'],None),
 'Documentary Requirements':(['DOCUMENTARY_REQUIREMENTS'],None),'Minimum Opening Deposit':(['OPENING_BALANCE'],None),
 'Maintaining Balance':(['MAINTAINING_BALANCE'],None),'Interest Rate':(['INTEREST_RATE'],None),
 'Applicable Fees':(['FEE'],None),'Processing Fees':(['FEE'],['Processing Fees','Processing','Processing cap','Admin fee']),
 'Collateral Requirements':(['COLLATERAL_REQUIREMENTS'],None),'Product Description':(['PUBLISHED_PRODUCT_DETAILS','PRODUCT_PURPOSE'],None)}
 for f,(attrs,fields) in selectors.items():
  rr=best(pid,attrs,fields)
  if rr:put(vals,sup,f,rr['Raw_Value'],rr['Phase7_Status']=='VERIFIED')
 for f in ['Minimum Loan Amount','Maximum Loan Amount','Minimum Loan Term','Maximum Loan Term']:
  rr=best(pid,None,[f])
  if rr:put(vals,sup,f,rr['Raw_Value'],rr['Phase7_Status']=='VERIFIED')
 # Do not duplicate a composite schedule into both minimum and maximum.
 rr=best(pid,['LOAN_AMOUNT'])
 if rr:
  for f,col in [('Minimum Loan Amount','Numeric_Min'),('Maximum Loan Amount','Numeric_Max')]:
   if vals.get(f) is None and rr.get(col) is not None:put(vals,sup,f,str(rr[col])+' '+str(rr['Currency'] or ''),rr['Phase7_Status']=='VERIFIED')
 rate=best(pid,['INTEREST_RATE'])
 if rate:put(vals,sup,'Interest Rate Type',rate['Financial_Basis'],rate['Phase7_Status']=='VERIFIED')
 put(vals,sup,'Effective Date',p['Effective_Date'],ident and bool(p['Effective_Date']))
 return vals,sup
for p in products:
 vals,sup=product_values(p);projection('Product Catalog',p['Product_ID'],p['Bank_ID'],vals,sup)
 if p['Service_Category'].startswith('LOAN_'):
  vals,sup=product_values(p,True);projection('Loan Product Details',p['Product_ID'],p['Bank_ID'],vals,sup)
# Keep original category-only loan disclosures in a separate, labelled cohort, not fake named contracts.
for r in reviewed:
 if r['Duplicate_Of']:continue
 p=PRODUCTS.get(r['Product_ID'],{});ok=r['Phase7_Status']=='VERIFIED';s=SOURCES[r['Source_Key']]
 if r['Attribute']=='INTEREST_RATE':
  vals={'Product ID':r['Product_ID'],'Product Category':p.get('Original_Category'),'Product Name':r['Product_Name'],
   'Currency':r['Currency'],'Published Interest Rate':r['Raw_Value'],'Published Rate Period':r['Rate_Period'] if r['Rate_Period']!='NOT_DISCLOSED' else None,
   'Rate Type':r['Financial_Basis'],'Term / Balance Tier':r.get('Term_Tier_Original') or r.get('Tenor') or r['Conditions'],
   'Minimum Deposit Amount':r.get('Balance_From'),'Effective Date':r['Effective_Date'],'Official Source URL':s['Official_URL'],'Access Date':r['Access_Date']}
  projection('Interest Rates',r['Record_ID'],r['Bank_ID'],vals,{f:ok for f in vals})
 elif r['Attribute'] in ['FEE','OPENING_BALANCE','MAINTAINING_BALANCE','MIN_EARNING_BALANCE']:
  vals={'Product ID':r['Product_ID'],'Product Name':r['Product_Name'],'Fee Category':r['Attribute'],'Fee Name':r['Fee_Type'] or r['Field'],
  'Fee Amount / Schedule':r['Raw_Value'] if r['Attribute']=='FEE' else None,'Currency':r['Currency'],'Charging Frequency':r['Fee_Frequency'],
  'Fee Conditions':r['Conditions'],'Minimum Opening Deposit':r['Raw_Value'] if r['Attribute']=='OPENING_BALANCE' else None,
  'Maintaining Balance':r['Raw_Value'] if r['Attribute']=='MAINTAINING_BALANCE' else None,'Minimum Balance to Earn Interest':r['Raw_Value'] if r['Attribute']=='MIN_EARNING_BALANCE' else None,
  'Effective Date':r['Effective_Date'],'Official Source URL':s['Official_URL'],'Access Date':r['Access_Date']}
  projection('Fees and Balances',r['Record_ID'],r['Bank_ID'],vals,{f:ok for f in vals})
 # Provenance completeness is measured per actual record-to-source relationship, not per nonempty URL.
 vals={'Bank ID':r['Bank_ID'],'Product ID':r['Product_ID'],'Related Record ID':r['Record_ID'],
 'Dataset Requirement ID':'D015' if r['Attribute']=='INTEREST_RATE' else 'D016' if r['Attribute'] in ['FEE','OPENING_BALANCE','MAINTAINING_BALANCE','MIN_EARNING_BALANCE'] else 'D014',
 'Product Name':r['Product_Name'],'Source Title':None,'Source URL':s['Official_URL'],'Source Type':s['Evidence_Mode'],
 'Published Date':s['Publication_Date'],'Effective Date':r['Effective_Date'],'Access Date':s['Access_Date'],
 'Relevant Page or Section':r['Evidence_Locator'],'Supporting Evidence':EV[r['Record_ID']]['Value_Support'] if EV[r['Record_ID']]['Adequate_Traceable_Support'] else None}
 projection('Source Provenance',r['Record_ID'],r['Bank_ID'],vals,{f:EV[r['Record_ID']]['Adequate_Traceable_Support'] for f in vals})
for r in issue_review:
 if r['Cohort']=='PHASE1_FINDINGS':continue
 vals={'Requirement ID':'D018','Affected Field':r['Topic'],'Issue Type':r['Cohort'],'Issue Description':r['Original_Finding'],
 'Original Value':None,'Corrected Value':r['Reassessment'] if r['Reassessment'].startswith('RESOLVED') else None,
 'Severity':'REVIEW','Resolution':r['Closure_Limit'],'Source URL':None,'Verification Date':DATE,'Validation Status':r['Reassessment']}
 projection('Validation',r['Issue_ID'],r['Bank_ID'],vals,{f:r['Reassessment'].startswith('RESOLVED') for f in vals})
metrics=[];reqs={'Service Availability':'D012','Loan Types':'D013','Loan Product Details':'D013','Product Catalog':'D014','Interest Rates':'D015','Fees and Balances':'D016','Source Provenance':'D017','Validation':'D018'}
for ds,rows in project.items():
 cells=[r for r in cell_support if r['Dataset']==ds];n=sum(r['Substantive'] for r in cells);support=sum(r['Source_Supported'] for r in cells)
 baseline=next(r for r in phase1['Completion_Summary'] if r['Dataset']==ds);den=len(cells)
 metrics.append({'Requirement':reqs[ds],'Dataset':ds,'Phase1_Rows':baseline['Records'],'Phase7_Rows':len(rows),'Profile_Fields':len(profiles[ds]),
 'Phase1_Field_Completeness':baseline['Field_Completeness'],'Phase7_Substantive_Cells':n,'Phase7_Profile_Denominator':den,'Phase7_Field_Completeness':n/den if den else None,
 'Phase7_Source_Supported_Cells':support,'Phase7_Source_Supported_Completeness':support/den if den else None,
 'Phase7_Banks_With_Rows':len({r['Bank_ID'] for r in rows if r['Bank_ID'] in BANKS}),'Bank_Denominator':49,
 'Comparison_Limit':'Same Phase1 field classifier/profile; new granular record universe. Raw percentage delta is not a like-for-like truth or total offered-product completion score.'})
# Original-cohort mapping comparison retains exactly the Phase1 denominators.
cohort=[]
for ds,name,den,old in [('Interest Rates','Original Interest Rates',362,27),('Fees and Balances','Original Fees and Balances',96,32)]:
 rs=[m for m in mappings if m['Dataset']==name];linked=[m for m in rs if m.get('Product_ID')]
 supported=[m for m in linked if identity[m['Product_ID']][0]]
 cohort.append({'Dataset':ds,'Fixed_Original_Denominator':den,'Phase1_Structural_Links':old,'Phase1_Mapping_Rate':old/den,
 'Phase7_Structural_Links':len(linked),'Phase7_Structural_Mapping_Rate':len(linked)/den,
 'Phase7_Identity_Supported_Links':len(supported),'Phase7_Identity_Supported_Mapping_Rate':len(supported)/den,
 'Financial_Values_Verified_By_Mapping':False})
# Static MySQL schema inspection plus isolated logical FK/type tests; no live connection/import.
schema=(ROOT/'database/phase3/final_schema.sql').read_text(encoding='utf-8')
compat=[]
for field,limit,rows in [('Product_ID',40,products),('Official_Product_Name',512,products),('Bank_ID',16,products),('Record_ID',120,claims)]:
 lengths=[len(str(r.get(field) or '')) for r in rows]
 compat.append({'Aspect':field,'Target_Limit':limit,'Maximum_Observed':max(lengths),'Result':'PASS_WIDTH' if max(lengths)<=limit else 'BLOCKED_LENGTH','Action':'Schema-only inspection; not a live import'})
compat.extend([
 {'Aspect':'Rate period enums','Target_Limit':None,'Maximum_Observed':None,'Result':'ADAPTER_REQUIRED','Action':'PER_ANNUM→ANNUAL; PER_MONTH→MONTHLY; other/multiple periods→UNKNOWN with raw basis retained; never annualize.'},
 {'Aspect':'Verification/status enums','Target_Limit':None,'Maximum_Observed':None,'Result':'ADAPTER_REQUIRED','Action':'Historical/conflicting/unresolved/disclosure states do not map directly to VERIFIED. Preserve raw/status in staging payload.'},
 {'Aspect':'Controlled VERIFIED evidence','Target_Limit':None,'Maximum_Observed':None,'Result':'NOT_OPERATIONALLY_IMPORT_READY','Action':'Schema requires reviewed_by, verified_on and valid_until; do not invent a reviewer or source validity date.'},
 {'Aspect':'Classification discrepancies','Target_Limit':None,'Maximum_Observed':None,'Result':'APPROVAL_REQUIRED_BEFORE_MASTER_CHANGE','Action':'Four canonical vs BSP classification conflicts retained; no master reclassification.'},
 {'Aspect':'Date precision','Target_Limit':None,'Maximum_Observed':None,'Result':'ADAPTER_REQUIRED','Action':'Non-day dates cannot be inserted as invented SQLDATEs; keep NULL plus original precision/payload.'},
 {'Aspect':'Import/source keys','Target_Limit':None,'Maximum_Observed':None,'Result':'ADAPTER_REQUIRED','Action':'String evidence/source IDs need explicit BIGINT crosswalk and source-file/batch registration; generated CSV row numbering must meet source_row>=2.'},
 {'Aspect':'Live MySQL execution','Target_Limit':None,'Maximum_Observed':None,'Result':'NOT_EXECUTED','Action':'No live SQL/credentials/database writes; static schema and SQLite logical tests only.'}])
dbtests=[];db=sqlite3.connect(':memory:');db.execute('PRAGMA foreign_keys=ON')
db.executescript('CREATE TABLE banks(bank_id TEXT PRIMARY KEY); CREATE TABLE products(product_id TEXT PRIMARY KEY, bank_id TEXT NOT NULL REFERENCES banks(bank_id),UNIQUE(product_id,bank_id)); CREATE TABLE facts(record_id TEXT PRIMARY KEY,bank_id TEXT NOT NULL REFERENCES banks(bank_id),product_id TEXT,FOREIGN KEY(product_id,bank_id) REFERENCES products(product_id,bank_id));')
db.executemany('INSERT INTO banks VALUES(?)',[(b,) for b in BANKS])
db.executemany('INSERT INTO products VALUES(?,?)',[(p['Product_ID'],p['Bank_ID']) for p in products])
db.executemany('INSERT INTO facts VALUES(?,?,?)',[(r['Record_ID'],r['Bank_ID'],r['Product_ID']) for r in claims]);db.commit()
dbtests.append({'Test':'All canonical banks/products/claims satisfy isolated PK/FKs','Result':'PASS','Meaning':'Logical schema relationships, not liveMySQL engine/DDL equivalence'})
def rejected(sql,params):
 try:db.execute(sql,params);db.rollback();return False
 except sqlite3.IntegrityError:db.rollback();return True
dbtests.append({'Test':'Duplicate fact PK rejected','Result':'PASS' if rejected('INSERT INTO facts VALUES(?,?,?)',(claims[0]['Record_ID'],claims[0]['Bank_ID'],claims[0]['Product_ID'])) else 'FAIL','Meaning':'Negative integrity test'})
p=products[0];other=next(b for b in BANKS if b!=p['Bank_ID'])
dbtests.append({'Test':'Cross-bank product FK rejected','Result':'PASS' if rejected('INSERT INTO facts VALUES(?,?,?)',('BAD-TEST',other,p['Product_ID'])) else 'FAIL','Meaning':'Negative ownership test'})
dbtests.append({'Test':'Unknown product FK rejected','Result':'PASS' if rejected('INSERT INTO facts VALUES(?,?,?)',('BAD-TEST',other,'PRD-MISSING')) else 'FAIL','Meaning':'Negative foreign-key test'})
db.close()

field_review=[]
for r in reviewed:
 p=PRODUCTS.get(r['Product_ID']);date_result='UNDISCLOSED' if not r['Effective_Date'] else 'DAY' if len(r['Effective_Date'])==10 else 'PARTIAL_DATE_NOT_SQL_DATE'
 field_review.append({'Record_ID':r['Record_ID'],'Bank_ID':r['Bank_ID'],'Bank_PK_Exists':r['Bank_ID'] in BANKS,
 'Product_FK_Valid':not r['Product_ID'] or (p is not None and p['Bank_ID']==r['Bank_ID']),
 'Source_FK_Valid':r['Source_Key'] in SOURCES,'Raw_Row_FK_Valid':r['Raw_Ref'] in RAW,
 'Financial_Attribute':r['Attribute'],'Numeric_Parsing':r['Numeric_Parsing'],'Numeric_Value':r['Numeric_Value'],
 'Currency':r['Currency'],'Rate_Period':r['Rate_Period'],'Effective_Date':r['Effective_Date'],'Date_Assessment':date_result,
 'Expiration_Date':r['Expiration_Date'],'Missing_Or_Unresolved':r['Phase7_Status'] in ['UNRESOLVED','NOT_PUBLICLY_DISCLOSED'],
 'Duplicate_Of':r['Duplicate_Of'],'Conflict_Group':r['Conflict_Group'],'Status':r['Phase7_Status']})
service_review=[]
for s in services:
 pid=s['Product_ID'];supported=bool(pid and identity[pid][0] and s.get('Source_Key') and archive_ok(s['Source_Key']))
 if s['Scope'].startswith('REGULATORY'):status='REGULATORY_AUTHORIZATION_ONLY_NOT_AVAILABILITY'
 elif 'TEMPORARILY_UNAVAILABLE' in s['Availability_Standard']:status='UNAVAILABLE_TEMPORARY'
 elif 'PLANNED' in s['Availability_Standard']:status='UNAVAILABLE_NOT_YET_CONFIRMED_LAUNCHED'
 elif supported:status='PUBLISHED_SCOPED_SERVICE_NOT_CURRENT_AVAILABILITY_CERTIFICATION'
 else:status='UNRESOLVED_AVAILABILITY_EVIDENCE'
 service_review.append(dict(s,Phase7_Service_Assessment=status,Published_Product_Identity_Supported=supported))
cohorts=Counter(r['Cohort'] for r in issue_review)
summary=[
 {'Metric':'Claims reviewed','Count':len(reviewed),'Definition':'Every Phase6claim, including historical/unresolved/duplicates'},
 {'Metric':'Unique claims','Count':sum(not r['Duplicate_Of'] for r in reviewed),'Definition':'Exact duplicate links retained, excluded only from status metrics'},
 {'Metric':'Phase7verified unique claims','Count':sum(r['Phase7_Status']=='VERIFIED' and not r['Duplicate_Of'] for r in reviewed),'Definition':'Official scoped value+sourcehash+locator+product identity; period gate on rates; published disclosure only'},
 {'Metric':'Previouslyverified downgraded','Count':sum(r['Before_Status']=='VERIFIED' and r['After_Status']!='VERIFIED' for r in changes),'Definition':'No longer counts as verified when support/semantic gates fail'},
 {'Metric':'Bankclassificationconflicts','Count':sum(r['Classification_Result']!='MATCH' for r in bankcheck),'Definition':'Official archived BSP vs unchanged canonical master'},
 {'Metric':'Issues reassessed','Count':len(issue_review),'Definition':'Overlapping cohorts retained; not unique missing financial facts'},
 {'Metric':'FreshpublicGETattempts','Count':len(rechecks),'Definition':'Response archived; HTTP200doesnotmeanverified'},
 {'Metric':'Database operational readiness','Count':0,'Definition':'No liveMySQLtest/import; adapter, review and evidence-validity requirements remain'}]
status_count=Counter(r['Phase7_Status'] for r in reviewed if not r['Duplicate_Of'])
tables_out={'Read_Me':[
 {'Topic':'Verification','Meaning':'Verified is scoped officially published claim support, not filled cells or current product availability. New Phase7 status is separate from original Phase6state.'},
 {'Topic':'Unavailability','Meaning':'UNAVAILABLE refers to an explicit channel/product condition; UNRESOLVED or NOT_PUBLICLY_DISCLOSED are not non-offers. N/A remains separate.'},
 {'Topic':'Completeness','Meaning':'Exact Phase1 profiles/classifier plus normalized unknown-enum handling; presence and supported-field metrics separate. Granularity/record counts changed; no invented offered-product universe.'},
 {'Topic':'Original cohort','Meaning':'Fixed362rate/96fee mapping denominators retained; structural IDs and evidence-supported identities reported separately.'},
 {'Topic':'Database','Meaning':'Static savedMySQLschema and isolated in-memorySQLite relational tests only; no liveSQL, schema changes or import.'}],
 'Summary':summary,'Bank_Identity_Class':bankcheck,'Products_Reviewed':product_review,'Claims_Reviewed':reviewed,
 'Evidence_Adequacy':evidence,'Field_Key_Validation':field_review,'Service_Review':service_review,'URL_Review':urlreview,
 'Completeness_D012_D018':metrics,'Original_Cohort_Mapping':cohort,'Field_Completeness_Cells':cell_support,
 'Phase1_Baseline':phase1['Completion_Summary'],'Issues_Reinvestigated':issue_review,'Status_Changes':changes,
 'Duplicate_Reinvestigation':duplicate_review,'Missing_Product_Candidates':new_gaps,'Database_Compatibility':compat,'Isolated_DB_Tests':dbtests,
 'Phase6_Conflict_Register':rd(P6/'Conflict_Register.json'),'Phase6_Exact_Duplicates':rd(P6/'Exact_Duplicates.json')}
for status in ['VERIFIED','HISTORICAL','UNRESOLVED','NOT_APPLICABLE','NOT_PUBLICLY_DISCLOSED','CONFLICTING']:
 tables_out[status]=[r for r in reviewed if r['Phase7_Status']==status and not r['Duplicate_Of']]
for name,rows in tables_out.items():
 dump(C/(name+'.json'),rows)
 if rows:
  keys=list(dict.fromkeys(k for r in rows for k in r))
  with (C/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:
   w=csv.DictWriter(f,fieldnames=keys,lineterminator='\n');w.writeheader()
   for r in rows:w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list,tuple)) else v for k,v in r.items()})
dump(V/'EVIDENCE_SUPPORTED_PUBLISHED_CLAIMS.json',tables_out['VERIFIED'])
dump(OUT/'REVIEW_METRICS.json',{'Counts':{k:len(v) for k,v in tables_out.items()},'Status':status_count,'Issue_Cohorts':cohorts})
dump(OUT/'RULES.json',{'Verification_Gates':['recognized subject bank/regulator domain','archive SHA256','resolvable bounded locator','scoped value support','supported product identity or legitimate bank scope','explicit period support for rate','no unresolved source conflict'],
 'No_Upgrade_From_Population':True,'No_Fabricated_Dates_Or_Mappings':True,'Live_Import':False})
book=Workbook();book.remove(book.active);large=[]
def worksheet(name,rows):
 ws=book.create_sheet(name[:31]);keys=list(dict.fromkeys(k for r in rows for k in r)) if rows else ['Status'];ws.append(keys)
 for r in rows:
  values=[]
  for k in keys:
   v=r.get(k)
   if isinstance(v,(dict,list,tuple)):v=json.dumps(v,ensure_ascii=False)
   if isinstance(v,str) and len(v)>32000:
    lid=hid('TEXT-',name,k,v)
    for off in range(0,len(v),28000):large.append({'Text_ID':lid,'Part':off//28000+1,'Value':v[off:off+28000]})
    v=lid
   values.append(v)
  ws.append(values)
 for row in ws:
  for c in row:
   if isinstance(c.value,str):c.data_type='s'
 for c in ws[1]:c.font=Font(bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='17365D')
 ws.freeze_panes='A2';ws.auto_filter.ref=ws.dimensions
 for col,k in enumerate(keys,1):ws.column_dimensions[ws.cell(1,col).column_letter].width=min(65,max(20,len(k)+3))
for name,rows in tables_out.items():worksheet(name,rows)
if large:
 large=list({(r['Text_ID'],r['Part']):r for r in large}.values());worksheet('Long_Text',large)
dump(C/'Long_Text.json',large)
xf=OUT/'PHASE_07_VALIDATION.xlsx';book.save(xf);book.close()
dump(OUT/'WORKBOOK_TABLE_COUNTS.json',{k[:31]:len(v) for k,v in tables_out.items()})
print(json.dumps({'Status':dict(status_count),'Products':len(products),'Issues':dict(cohorts),'ClassificationConflicts':[r['Bank_ID'] for r in bankcheck if r['Classification_Result']!='MATCH'],'Completeness':metrics},ensure_ascii=False),flush=True)



