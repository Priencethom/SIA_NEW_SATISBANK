"""Phase 6 normalization. Reads existing evidence; writes only Phase_06_Standardization folders."""
import csv,hashlib,json,re,shutil,unicodedata,zipfile
from collections import Counter,defaultdict
from datetime import date,datetime
from decimal import Decimal,InvalidOperation
from pathlib import Path
from openpyxl import Workbook,load_workbook
from openpyxl.styles import Font,PatternFill,Alignment

ROOT=Path(__file__).resolve().parents[3]
TAG='Phase_06_Standardization'
OUT=ROOT/'datasets/05_Validation_Reports'/TAG
RAW=ROOT/'datasets/02_Raw_Extracted_Data'/TAG
CLEAN=ROOT/'datasets/03_Cleaned_Data'/TAG
VER=ROOT/'datasets/04_Verified_Data'/TAG
DATE='2026-11-29'
BASE=ROOT/'datasets/E_Services & products.xlsx'
P2=ROOT/'datasets/03_Cleaned_Data/Phase_02_BSP'
P3=ROOT/'datasets/03_Cleaned_Data/Phase_03_Rural_Cooperative'
P4=ROOT/'datasets/03_Cleaned_Data/Phase_04_Major_Banks'
P5=ROOT/'datasets/03_Cleaned_Data/Phase_05_Digital_Banks'
def rd(p):return json.loads(p.read_text(encoding='utf-8'))
def enc(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,default=lambda x:x.isoformat() if isinstance(x,(date,datetime)) else str(x))
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hid(prefix,*parts):return prefix+hashlib.sha256('|'.join(str(x) for x in parts).encode()).hexdigest()[:16].upper()
def txt(s):
 if s is None:return None
 return re.sub(r'\s+',' ',unicodedata.normalize('NFKC',str(s)).replace('\ufeff','')).strip()
def key(s):return re.sub(r'[^a-z0-9]','',(txt(s) or '').casefold())
def validpid(p):return bool(re.fullmatch(r'PRD-\d{4,}',str(p or '')))
def read_xlsx(p):
 w=load_workbook(p,read_only=True,data_only=True);d={}
 for s in w:
  rows=iter(s.values);head=next(rows);d[s.title]=[dict(zip(head,r)) for r in rows]
 w.close();return d
original=read_xlsx(BASE)
master=read_xlsx(ROOT/'datasets/06_Backup/Phase_01_Audit/B_Bank master & scope_REFERENCE_BACKUP.xlsx')['Bank Master']
banks={r['Bank ID']:r for r in master if r.get('Bank ID')}
assert len(banks)==49
bankrows=[{'Bank_ID':b,'Canonical_Bank_Name':r['Official Bank Name'],'Legal_Bank_Name':r.get('Registered/Legal Bank Name'),
 'Classification':r['Bank Type'],'Official_Website':r['Official Website'],'Authority':'Existing canonical bank master; not reclassified in Phase6'} for b,r in banks.items()]
raw=[];audit=[];lineage=[];sources=[];SM={};issues=[];mapping=[];products=[];claims=[];services=[];variants=[];outside=[]
def rawrow(phase,table,i,d,file):
 ref=f'{phase}|{table}|{i}'
 raw.append({'Raw_Ref':ref,'Phase':phase,'Input_File':str(file).replace(str(ROOT)+str(Path('/')),''),'Input_Table':table,'Input_Row':i,
 'Raw_SHA256':hashlib.sha256(enc(d).encode()).hexdigest(),'Raw_Values_JSON':enc(d)})
 return ref
# All original worksheets, including earlier raw snapshots, are preserved once as raw evidence.
OR={}
for tab,rows in original.items():
 OR[tab]=[(r,rawrow('BASE',tab,i,r,'datasets/E_Services & products.xlsx')) for i,r in enumerate(rows,2)]
def load_table(phase,folder,name):
 p=folder/(name+'.json');a=rd(p)
 return [(r,rawrow(phase,name,i,r,p.relative_to(ROOT).as_posix())) for i,r in enumerate(a,1)]
def source(phase,sid,url=None,file=None,hashval=None,**kw):
 sk=phase+'|'+str(sid)
 if sk in SM:return sk
 p=ROOT/str(file).replace('\\','/') if file else None
 row={'Source_Key':sk,'Source_Phase':phase,'Original_Source_ID':sid,'Official_URL':txt(url),'Archive_File':str(file).replace('\\','/') if file else None,
 'Archive_SHA256':hashval or (sha(p) if p and p.is_file() else None),'Evidence_Mode':kw.pop('mode','OFFICIAL_ARCHIVE' if file else 'CITATION_ONLY'),
 'HTTP_Status':kw.pop('http',None),'Access_Date':kw.pop('access',None),'Publication_Date_Original':kw.pop('pub',None),
 'Source_AsOf_Original':kw.pop('asof',None),'Capture_Notes':kw.pop('notes',None)}
 SM[sk]=row;sources.append(row);return sk
for phase,folder in [('P3',P3),('P4',P4)]:
 for r,ref in load_table(phase,folder,'source_register'):
  source(phase,r['Source_ID'],r.get('Requested_URL'),r.get('File'),r.get('SHA256'),http=r.get('HTTP_Status'),
   access=r.get('Access_Date'),pub=r.get('Publication Date',r.get('Publication_Date')),notes=r.get('Status'))
m5=rd(P5/'PHASE05_MODEL.json')
for r in m5['Sources']:
 source('P5',r['Source_ID'],r['Official_Source_URL'],r.get('Archived_File'),r.get('SHA256'),mode=r.get('Evidence_Mode'),http=r.get('HTTP_Status'),
 access=r.get('Access_Date'),pub=r.get('Publication_Or_AsOf_Date'),notes=r.get('Capture_Status'))
for r in rd(ROOT/'datasets/01_Official_Sources'/TAG/'SOURCE_MANIFEST.json'):
 source('P6',r['Source_ID'],r['Requested_URL'],r.get('File'),r.get('SHA256'),http=r.get('HTTP_Status'),access=r.get('Access_Date'),notes=r.get('Status'))
for sid,url,fn in [
 ('WB-AUB','https://www.aub.com.ph/deposit/timeDeposit','WEB_001_mapping_verification.txt'),
 ('WB-SEC-RATES','https://www.securitybank.com/personal/accounts/time-deposit/time-deposit-rates/','WEB_004_security_rate_tables.txt'),
 ('WB-SEC-PRODUCTS','https://www.securitybank.com/personal/accounts/time-deposit/','WEB_002_mapping_evidence.txt')]:
 p=RAW/fn
 source('P6',sid,url,p.relative_to(ROOT).as_posix(),sha(p),mode='PARTIAL_OFFICIAL_BROWSER_EVIDENCE',access=DATE,notes='Direct download unavailable; archived official-page excerpt, not full HTML')
for r,ref in OR['Source Provenance']:
 source('BASE',r['Unique Source ID'],r.get('Source URL'),pub=r.get('Published Date'),asof=r.get('Effective Date'),access=r.get('Access Date'),notes=r.get('Verification Status'))
def cite(phase,r,url=None):
 if phase in ['P3','P4']:sid=r.get('Source ID')
 elif phase=='P5':sid=r.get('Source_ID')
 elif phase=='P2':sid=r.get('Source')
 else:sid=hid('CITE-',url)
 return source(phase,sid,url,r.get('Source_File',r.get('Source File')),r.get('Source_SHA256',r.get('Source SHA256')),access=r.get('Access_Date',r.get('Access Date')),asof=r.get('Document_As_Of'))
def date_norm(v):
 if v is None:return None,'NOT_DISCLOSED'
 if isinstance(v,(datetime,date)):return v.date().isoformat() if isinstance(v,datetime) else v.isoformat(),'DAY'
 s=txt(v)
 if re.fullmatch(r'\d{4}-\d{2}-\d{2}(?:T.*)?',s):
  try:return date.fromisoformat(s[:10]).isoformat(),'DAY'
  except ValueError:return None,'INVALID_RETAINED'
 if re.fullmatch(r'\d{4}-\d{2}',s):return s,'MONTH'
 if re.fullmatch(r'\d{4}',s):return s,'YEAR'
 if re.fullmatch(r'Q[1-4]\s+\d{4}',s,re.I):return s.upper(),'QUARTER'
 for fmt in ['%B %d, %Y','%b %d, %Y','%d %B %Y']:
  try:return datetime.strptime(s,fmt).date().isoformat(),'DAY'
  except ValueError:pass
 return None,'UNRESOLVED_LITERAL' if s and not re.search(r'not |none|n/a',s,re.I) else 'NOT_DISCLOSED'
def curr(v):
 s=txt(v) or ''
 tokens=set(re.findall(r'(?<![A-Z])(?:PHP|USD|CNY|JPY|EUR|GBP|SGD|AUD|HKD|NZD|CHF|CAD)(?![A-Z])',s.upper()))
 if len(tokens)==1:return next(iter(tokens)),'EXPLICIT_CODE'
 if len(tokens)>1:return None,'MULTI_CURRENCY_SCHEDULE'
 if '₱' in s or re.search(r'\b(?:PhP|Peso|Pesos)\b',s,re.I):return 'PHP','EXPLICIT_PESO'
 if re.search(r'US\s*\$',s):return 'USD','EXPLICIT_US_DOLLAR'
 for name,code in [('US Dollar','USD'),('U.S. Dollar','USD'),('Chinese Yuan','CNY'),('Japanese Yen','JPY'),('Euro','EUR'),('British Pound','GBP')]:
  if re.search(r'\b'+re.escape(name)+r'\b',s,re.I):return code,'EXPLICIT_CURRENCY_NAME'
 return None,'NOT_ESTABLISHED'
def period(v):
 s=(txt(v) or '').lower().replace('_',' ')
 ann=bool(re.search(r'p\.?\s*a\.?|per annum|annual|yearly|per year',s))
 mon=bool(re.search(r'p\.?\s*m\.?|monthly|per month|/mo\b',s))
 if ann and mon:return 'MULTIPLE_PERIODS_RETAINED'
 if ann:return 'PER_ANNUM'
 if mon:return 'PER_MONTH'
 if 'per day' in s or 'daily' in s:return 'PER_DAY'
 if 'per_transaction' in s or 'per transaction' in s:return 'PER_TRANSACTION'
 return 'NOT_DISCLOSED'
def parse_value(v,field):
 s=txt(v) or ''
 result={'Numeric_Value':None,'Numeric_Min':None,'Numeric_Max':None,'Numeric_Qualifier':None,'Numeric_Parsing':'TEXT_SCHEDULE_RETAINED'}
 if re.search(r'not (?:publicly disclosed|published|disclosed|stated)|not yet collected|based on market|prevailing|tiered|not found',s,re.I):
  result['Numeric_Parsing']='NO_FIXED_DISCLOSED_VALUE';return result
 if re.fullmatch(r'N[./]?A\.?|not applicable',s,re.I):result['Numeric_Parsing']='NOT_APPLICABLE';return result
 if s.lower() in ['free','none','no minimum','waived','nil'] and field in ['FEE','OPENING_BALANCE','MAINTAINING_BALANCE','MIN_EARNING_BALANCE']:
  result.update(Numeric_Value=0,Numeric_Qualifier='EXPLICIT_NONE',Numeric_Parsing='EXPLICIT_ZERO');return result
 # Entire value must be a single number or simple range; do not grab the first amount in a schedule.
 clean=re.sub(r'^(?:PHP|USD|CNY|JPY|EUR|GBP|PhP|P|₱|US\$)\s*','',s,flags=re.I).replace(',','')
 clean=re.sub(r'\s*(?:%|p\.a\.|per annum|annually|monthly|per month|p\.m\.)\s*',' ',clean,flags=re.I).strip()
 if re.fullmatch(r'-?\d+(?:\.\d+)?',clean):
  result.update(Numeric_Value=float(Decimal(clean)),Numeric_Qualifier='EXACT',Numeric_Parsing='SINGLE_EXPLICIT_NUMBER')
 elif re.fullmatch(r'\d+(?:\.\d+)?\s*[-–]\s*\d+(?:\.\d+)?',clean):
  a,b=re.split(r'\s*[-–]\s*',clean);result.update(Numeric_Min=float(Decimal(a)),Numeric_Max=float(Decimal(b)),Numeric_Qualifier='RANGE',Numeric_Parsing='SIMPLE_RANGE')
 elif re.fullmatch(r'(?:up to|as low as|from|at least)\s+\d+(?:\.\d+)?',clean,re.I):
  val=float(re.search(r'\d+(?:\.\d+)?',clean).group());qual=re.match(r'[a-z ]+',clean,re.I).group().strip().upper().replace(' ','_')
  result.update(Numeric_Qualifier=qual,Numeric_Parsing='QUALIFIED_BOUND')
  result['Numeric_Max' if qual=='UP_TO' else 'Numeric_Min']=val
 return result
def state(value,verification='',temporal=''):
 s=(txt(value) or '').lower();v=str(verification or '').upper();t=str(temporal or '').upper()
 if re.search(r'not applicable|^n[./]?a\.?$',s) or 'NOT_APPLICABLE' in v:return 'NOT_APPLICABLE'
 if re.search(r'not publicly disclosed|not published|not stated|requires direct bank inquiry',s) or 'REQUIRES_DIRECT_BANK_INQUIRY' in v:return 'NOT_PUBLICLY_DISCLOSED'
 if not s or 'not yet collected' in s:return 'UNVERIFIED'
 if any(x in v+t for x in ['EXPIRED','SUPERSEDED','HISTORICAL','ILLUSTRATION','DEACTIVATED_SERVICE']):return 'HISTORICAL'
 if any(x in v for x in ['CONFLICT','MALFORMED','UNDATED_CONDITIONAL','RECONFIRM','NOT_VERIFIED','TERMS_REQUIRE','CONDITIONS_UNDISCLOSED','IMAGE_NOT','MISSING']):return 'CONFLICTING' if 'CONFLICT' in v else 'UNVERIFIED'
 if any(x in v for x in ['INDEXED','REFERENCE_ONLY','PARTIALLY','NOT VERIFIED','NOT VERIFIED']):return 'UNVERIFIED'
 if v.startswith(('OFFICIAL','BSP_PUBLISHED','REUSED_PHASE3','DATED_CONDITIONAL')):return 'VERIFIED'
 return 'UNVERIFIED'
def cat(v):
 s=(txt(v) or '').lower()
 for pats,val in [
 (['time deposit'],'DEPOSIT_TIME'),(['basic deposit','bda'],'DEPOSIT_BASIC'),(['savings / checking'],'DEPOSIT_COMBINED'),
 (['checking','current account'],'DEPOSIT_CHECKING'),(['savings','stash'],'DEPOSIT_SAVINGS'),
 (['credit card'],'CARD_CREDIT'),(['debit card'],'CARD_DEBIT'),(['agricultur'],'LOAN_AGRICULTURAL'),
 (['microfinance'],'LOAN_MICROFINANCE'),(['housing','home loan'],'LOAN_HOUSING'),(['auto','vehicle','motorcycle'],'LOAN_VEHICLE'),
 (['salary','pension','teacher'],'LOAN_PAYROLL_PENSION'),(['business','sme','commercial'],'LOAN_BUSINESS'),
 (['loan','credit'],'LOAN_OTHER'),(['remittance'],'SERVICE_REMITTANCE'),(['trade finance'],'SERVICE_TRADE_FINANCE'),
 (['digital','mobile','online banking'],'SERVICE_DIGITAL'),(['payment'],'SERVICE_PAYMENT')]:
  if any(x in s for x in pats):return val
 return 'OTHER_UNCLASSIFIED'
def log(table,rid,ref,before,after,rules):
 audit.append({'Audit_ID':hid('A6-',table,rid,ref),'Output_Table':table,'Record_ID':rid,'Raw_Ref':ref,
 'Rules':'; '.join(rules),'Original_Values_JSON':enc(before),'Standardized_Values_JSON':enc(after),'Transformation_Date':DATE})
 lineage.append({'Output_Table':table,'Record_ID':rid,'Raw_Ref':ref})
# One catalog row per pre-existing product ID. All catalog versions remain in Raw_Records.
versions=defaultdict(list)
for r,ref in OR['Product Catalog']:
 versions[r['Unique Product ID']].append(('BASE',r,ref))
for phase,folder in [('P3',P3),('P4',P4)]:
 for r,ref in load_table(phase,folder,'product_catalog'):versions[r.get('Product ID',r.get('Unique Product ID'))].append((phase,r,ref))
for i,r in enumerate(m5['Products'],1):versions[r['Product_ID']].append(('P5',r,rawrow('P5','Products',i,r,'datasets/03_Cleaned_Data/Phase_05_Digital_Banks/Products.json')))
registry=rd(P5/'PRODUCT_ID_REGISTRY.json')
for pid,vs in sorted(versions.items()):
 phase,r,ref=vs[-1];bid=r.get('Bank_ID',r.get('Bank ID'));assert bid in banks
 name=txt(r.get('Official_Product_Name',r.get('Official Product Name')))
 category=r.get('Category',r.get('Product Category'));cc,cr=curr(r.get('Currency'))
 if not cc:
  cc,rr=curr(name)
  if cc:cr='EXPLICIT_OFFICIAL_NAME_DENOMINATION'
 sk=cite(phase,r,r.get('Source_URL',r.get('Source URL',r.get('Official Product URL'))))
 eff,ep=date_norm(r.get('Product_Effective_Date',r.get('Effective Date')))
 p={'Product_ID':pid,'Bank_ID':bid,'Bank_Name':banks[bid]['Official Bank Name'],'Classification':banks[bid]['Bank Type'],
 'Official_Product_Name':name,'Service_Category':cat(category),'Original_Category':category,'Currency':cc,'Currency_Status':cr,
 'Product_Level':'LEGACY_AGGREGATE' if pid in ['PRD-0035','PRD-0041'] else r.get('Record Level',r.get('Product Granularity','NAMED_PRODUCT')),
 'Source_Phase':phase,'Source_Key':sk,'Evidence_Locator':r.get('Evidence_Locator',r.get('Evidence Locator')),
 'Product_Status_Original':r.get('Availability_Status',r.get('Product Status',r.get('Product Status'))),
 'Effective_Date':eff,'Date_Precision':ep,'Access_Date':date_norm(r.get('Access_Date',r.get('Access Date',r.get('Last Verification Date'))))[0],
 'Raw_Ref':ref,'Version_Count':len(vs),'Preservation':'Original versions retained; latest research catalog label selected, not a current-availability guarantee'}
 products.append(p)
 for ph,rv,rf in vs:
  log('Products',pid,rf,rv,p,['CANONICAL_BANK','CANONICAL_CLASSIFICATION','PRODUCT_ID_PRESERVED','NAME_UNICODE_WHITESPACE','CATEGORY_DICTIONARY','EXPLICIT_CURRENCY_ONLY','CATALOG_VERSION_LINEAGE'])
PM={p['Product_ID']:p for p in products}
nextid=max(int(v.split('-')[1]) for v in registry.values())+1
def add_product(bid,name,category,sk,locator,currency,level='NAMED_PRODUCT'):
 global nextid
 k=bid+'|'+key(name)
 pid=registry.get(k)
 if not pid:pid=f'PRD-{nextid:04d}';nextid+=1;registry[k]=pid
 if pid in PM:return pid
 r={'Bank_ID':bid,'Official_Product_Name':name,'Source_Key':sk,'Evidence_Locator':locator,'Currency':currency,'Level':level}
 ref=rawrow('P6','Mapping_Evidence',len(products)+1,r,'Targeted archived official evidence')
 p={'Product_ID':pid,'Bank_ID':bid,'Bank_Name':banks[bid]['Official Bank Name'],'Classification':banks[bid]['Bank Type'],'Official_Product_Name':name,
 'Service_Category':category,'Original_Category':category,'Currency':currency,'Currency_Status':'EXPLICIT_OFFICIAL_DISCLOSURE',
 'Product_Level':level,'Source_Phase':'P6','Source_Key':sk,'Evidence_Locator':locator,'Product_Status_Original':'OFFICIALLY_NAMED_IDENTITY_CURRENT_TERMS_NOT_GUARANTEED',
 'Effective_Date':None,'Date_Precision':'NOT_DISCLOSED','Access_Date':DATE,'Raw_Ref':ref,'Version_Count':1,'Preservation':'Evidence-backed identity added to link legacy records; does not verify their financial values'}
 products.append(p);PM[pid]=p;log('Products',pid,ref,r,p,['OFFICIAL_IDENTITY_ADDITION','NEW_STABLE_REGISTRY_ID']);return pid
security_td=add_product('SB-041','Peso Time Deposit','DEPOSIT_TIME','P6|WB-SEC-RATES','Official browser L208–221','PHP')
security_sg=add_product('SB-041','Secure Goals Plus','DEPOSIT_TIME','P6|WB-SEC-RATES','Official browser L249–258','PHP')
rcbc_td=add_product('SB-031','RCBC Regular Time Deposit','DEPOSIT_TIME','P6|S6-E44804E33A6E','Content C4–17, PHP short/long-tenor sections','PHP','PRODUCT_FAMILY')
rcbc_dragon=add_product('SB-031','Dragon Checking Personal','DEPOSIT_CHECKING','P4|S4-F5515866863E','Content C21 and effectiveJuly1,2026 advisory','PHP')
aub_td=add_product('SB-002','Preferred Peso Time (Time Deposit)','DEPOSIT_TIME','P6|WB-AUB','Official browser L131–151','PHP')
metro_one=add_product('SB-023','AccountOne Checking Account','DEPOSIT_CHECKING','P4|S4-31C60C8AE093','Content C42 and C49–55','PHP')
metro_regular=add_product('SB-023','Regular Checking Account','DEPOSIT_CHECKING','P4|S4-31C60C8AE093','Content C42 and C56–60','PHP')
PM[metro_one]['Parent_Product_ID']='PRD-0353';PM[metro_regular]['Parent_Product_ID']='PRD-0353'
PM['PRD-0353']['Product_Level']='PRODUCT_FAMILY'
# Explicit aliases require the same bank and documented evidence; no fuzzy auto-linking.
ALIASES={}
def alias(bid,old,pid,reason):
 assert PM[pid]['Bank_ID']==bid
 ALIASES[(bid,key(old))]=(pid,reason,PM[pid]['Source_Key'])
def byname(bid,name):
 matches=[p['Product_ID'] for p in products if p['Bank_ID']==bid and key(p['Official_Product_Name'])==key(name)]
 assert len(matches)==1,(bid,name,matches)
 return matches[0]
for bid,old,new,reason in [
 ('SB-002','Home Loan',"AUB's Preferred Home Loan",'Same official home-loan identity and bank source'),
 ('SB-007','Smart Checking (Personal)','Smart Checking Accounts','Personal qualifier retained in raw; official product-family link'),
 ('SB-009','#MySaveUp (Debit Card)','#MySaveUp','Account instrument qualifier does not create another savings product'),
 ('SB-009','#SaveUp (Debit Card)','#SaveUp','Account instrument qualifier'),
 ('SB-009','Jumpstart Savings (Debit Card)','Jumpstart Savings','Exact savings label with instrument qualifier; separate Jumpstart label flagged for duplicate review'),
 ('SB-009','US Dollar Savings','US Dollar Savings (USD)','Explicit currency qualifier'),
 ('SB-011','My First Million Savings Account','CBS My First Million','Official catalog MyFirstMillion product family; bank-specific branding'),
 ('SB-012','Diamond Savings Account','CBC Diamond Savings','Official bank-prefix alias'),
 ('SB-012','Regular Time Deposit','CBC Regular Time Deposit','Official bank-prefix alias'),
 ('SB-016','Long Term Peso Time Deposit','Long Term PhP Time Deposit','Peso/PhP denomination synonym'),
 ('SB-020','LANDBANK PISO','LANDBANK PISO ACCOUNT','Account suffix'),
 ('SB-020','EASY Savings Plus','EASY Savings Plus (ESP)','Published acronym alias'),
 ('SB-020','High-Yield US Dollar Time Deposit','High-Yield US Dollar Time Deposit (HYUSDTD)','Published acronym alias'),
 ('SB-023','Passbook Regular Savings Account','Regular Savings Account with Passbook','Word-order account-instrument alias, not debit variant'),
 ('SB-023','Time Deposit','Time Deposit Account','Account suffix; online variant not assumed same'),
 ('SB-025','Hi-5 (5-year time deposit)','Hi-5','Named product plus tenor description'),
 ('SB-029','Peso Time Deposit','PSBank Peso Time Deposit','Official bank-prefix alias'),
 ('SB-029','Peso Passbook Savings','PSBank Peso Passbook Savings','Official bank-prefix alias'),
 ('SB-043','Personal Savings Account','Personal Savings Account','Exact identity')]:
 alias(bid,old,byname(bid,new),reason)
for old in ['Peso Time Deposit','Peso Time Deposit (long term)']:alias('SB-031',old,rcbc_td,'Official PHP time-deposit family includes short/long tenor sections; no USD table inferred')
alias('SB-031','Dragon Checking (Personal)',rcbc_dragon,'Explicit personal checking name in dated official advisory')
alias('SB-002','Peso Time Deposit',aub_td,'Official page calls the peso product Preferred Peso Time (Time Deposit)')
for old in ['Tonik Account (regular)','Tonik Account']:alias('SB-047',old,byname('SB-047','Tonik Account'),'Replace aggregatePRD-0035 with separately evidenced main account')
alias('SB-044','USD Time Deposit',byname('SB-044','Multi-Currency Time Deposit'),'Official current family supports USD only; identity link does not validate original2.5% example as offered interest')
# Existing digital IDs may contain clear balance/tenor descriptors; preserve underlying named product.
def map_product(bid,name,oldpid=None,currency=None,scope='PRODUCT'):
 if bid not in banks:return None,'OUTSIDE_CANONICAL_MASTER',[],None
 if scope!='PRODUCT':return None,scope,[],None
 nm=key(name)
 if re.search(r'not yet collected|unspecified|no published rates|category disclosure',str(name),re.I):return None,'UNRESOLVED_UNSPECIFIED_OR_CATEGORY_ONLY',[],None
 if (bid,nm) in ALIASES:
  pid,reason,sk=ALIASES[(bid,nm)]
  return pid,'SUPPORTED_EXPLICIT_ALIAS',[pid],reason+'; '+sk
 exact=[p for p in products if p['Bank_ID']==bid and key(p['Official_Product_Name'])==nm]
 if len(exact)==1:return exact[0]['Product_ID'],'EXACT_CANONICAL_NAME',[exact[0]['Product_ID']],exact[0]['Source_Key']
 if len(exact)>1:return None,'AMBIGUOUS_EXACT_NAME',[p['Product_ID'] for p in exact],None
 # Existing linkage is audited, not accepted across banks or across unresolved aggregate products.
 if validpid(oldpid) and oldpid in PM and PM[oldpid]['Bank_ID']==bid:
  if PM[oldpid]['Product_Level']=='LEGACY_AGGREGATE':return None,'UNRESOLVED_LEGACY_AGGREGATE',[oldpid],None
  return oldpid,'PRESERVED_PREEXISTING_SAME_BANK_LINK',[oldpid],'Original product link; financial value not upgraded'
 # Remove only explicit term/balance descriptors for digital products, not arbitrary marketing qualifiers.
 stripped=re.sub(r'\s*\((?:\d+\s*months?|balance below.*|PHP 5M.*|below PHP 5M|PHP 5,000.*)\)\s*$','',str(name),flags=re.I)
 cand=[p for p in products if p['Bank_ID']==bid and key(p['Official_Product_Name'])==key(stripped)]
 if len(cand)==1 and stripped!=name:return cand[0]['Product_ID'],'EXPLICIT_TERM_BALANCE_DESCRIPTOR',[cand[0]['Product_ID']],cand[0]['Source_Key']
 # Suggestions are review-only; never select a product by similarity or bank classification.
 candidates=[p['Product_ID'] for p in products if p['Bank_ID']==bid and (nm in key(p['Official_Product_Name']) or key(p['Official_Product_Name']) in nm) and len(nm)>5]
 return None,'UNRESOLVED_REQUIRES_PRODUCT_EVIDENCE',candidates,None

def attr(field):
 k=key(field)
 if k in ['interestrate','rate','annualinterestrate']:return 'INTEREST_RATE'
 if 'minimumopening' in k or 'initialdeposit' in k:return 'OPENING_BALANCE'
 if 'maintainingbalance' in k:return 'MAINTAINING_BALANCE'
 if 'minimumbalancetoearn' in k:return 'MIN_EARNING_BALANCE'
 if any(x in k for x in ['fee','charge']):return 'FEE'
 if 'loanamount' in k:return 'LOAN_AMOUNT'
 if 'loanterm' in k:return 'LOAN_TERM'
 if 'document' in k:return 'DOCUMENTARY_REQUIREMENTS'
 if 'eligib' in k:return 'ELIGIBILITY'
 return re.sub(r'\W+','_',str(field).upper()).strip('_')

claim_occurrences=defaultdict(int)
def claim(phase,ref,oid,bid,pid,field,value,sk,locator=None,verification='',temporal='',currency=None,basis=None,conditions=None,effective=None,expiry=None,access=None,scope='PRODUCT',extra=None):
 ck=(phase,ref,str(oid),str(field));claim_occurrences[ck]+=1
 rid=hid('REC6-',phase,ref,oid,field,claim_occurrences[ck])
 ef,ep=date_norm(effective);ex,xp=date_norm(expiry)
 cc,cr=curr(currency);value_cc,value_cr=curr(value)
 if value_cc:
  cr='EXPLICIT_VALUE_OVERRIDES_METADATA' if cc and value_cc!=cc else 'EXPLICIT_VALUE_DENOMINATION'
  cc=value_cc
 elif value_cr=='MULTI_CURRENCY_SCHEDULE':cc=None;cr=value_cr
 aa=attr(field);vs=state(value,verification,temporal)
 pp=period(basis or '')
 if pp=='NOT_DISCLOSED':pp=period(value)
 r={'Record_ID':rid,'Original_Record_ID':oid,'Phase':phase,'Bank_ID':bid,'Bank_Name':banks.get(bid,{}).get('Official Bank Name'),
 'Classification':banks.get(bid,{}).get('Bank Type'),'Product_ID':pid,'Product_Name':PM.get(pid,{}).get('Official_Product_Name'),
 'Record_Scope':scope,'Attribute':aa,'Field':txt(field),'Raw_Value':value,'Standardized_Text':txt(value),'Value_State':vs,
 'Source_Verification_Original':verification,'Temporal_Status':txt(temporal) or 'APPLICABILITY_NOT_ESTABLISHED',
 'Currency':cc,'Currency_Status':cr,'Currency_Metadata_Original':currency,'Currency_In_Value':value_cc,'Input_Field_Occurrence':claim_occurrences[ck],'Rate_Period':pp if aa=='INTEREST_RATE' else None,'Financial_Basis':txt(basis),
 'Fee_Type':txt(field) if aa=='FEE' else None,'Fee_Frequency':pp if aa=='FEE' else None,
 'Conditions':txt(conditions),'Effective_Date':ef,'Effective_Date_Precision':ep,'Expiration_Date':ex,
 'Access_Date':date_norm(access)[0],'Source_Key':sk,'Evidence_Locator':txt(locator),'Raw_Ref':ref,'Duplicate_Of':None,
 'Conflict_Group':None,'Resolution':None,**parse_value(value,aa)}
 if extra:r.update(extra)
 if r['Expiration_Date'] and len(r['Expiration_Date'])==10 and r['Expiration_Date']<DATE:r['Value_State']='HISTORICAL';r['Temporal_Status']='EXPIRED'
 claims.append(r)
 log('Claims',rid,ref,{'Raw_Value':value,'Verification':verification,'Bank_ID':bid,'Product_ID':pid,'Currency':currency,'Effective_Date':effective,'Basis':basis},
 {k:v for k,v in r.items() if k not in ['Record_ID','Raw_Ref','Raw_Value']},
 ['CANONICAL_BANK','PRODUCT_LINK_SCOPE','ATTRIBUTE_DICTIONARY','NULL_VS_ZERO','EXPLICIT_CURRENCY','NO_PERIOD_CONVERSION','DATE_PRECISION','STATUS_TAXONOMY','RAW_VALUE_RETAINED'])
 return r

def decision(dataset,oid,bid,name,oldpid,currency,ref):
 pid,status,cands,basis=map_product(bid,name,oldpid,currency)
 row={'Mapping_ID':hid('MAP6-',dataset,oid),'Dataset':dataset,'Original_Record_ID':oid,'Bank_ID':bid,
 'Original_Product_Name':name,'Original_Product_ID':oldpid,'Was_Previously_Unmapped':not validpid(oldpid),
 'Product_ID':pid,'Mapping_Status':status,'Candidate_Product_IDs_REVIEW_ONLY':'; '.join(cands),'Evidence_Or_Reason':basis,
 'Financial_Verification_Changed_By_Mapping':False,'Raw_Ref':ref}
 mapping.append(row);log('Product_Mappings',row['Mapping_ID'],ref,{'Product_ID':oldpid,'Product_Name':name},row,['SAME_BANK_PRODUCT_ID','NO_FUZZY_ASSIGNMENT','MAPPING_NOT_VALUE_VERIFICATION'])
 return pid
for r,ref in OR['Interest Rates']:
 cc,_=curr(r['Currency']);bid=r['Bank ID'];oid=r['Unique Rate ID']
 pid=decision('Original Interest Rates',oid,bid,r['Product Name'],r['Product ID'],cc,ref)
 sk=cite('BASE',r,r['Official Source URL'])
 claim('BASE',ref,oid,bid,pid,'Interest Rate',r['Published Interest Rate'],sk,'Original workbook Interest Rates row'+ref.rsplit('|',1)[1],
 r['Verification Status'],r['Rate Type'],currency=r['Currency'],basis=r['Published Rate Period'],conditions=str(r['Term / Balance Tier'])+'; '+str(r['Disclosure Notes']),
 effective=r['Effective Date'],expiry=r['Expiration Date'],access=r['Access Date'],
 extra={'Original_Product_ID':r['Product ID'],'Original_Product_Name':r['Product Name'],'Term_Tier_Original':r['Term / Balance Tier']})
for r,ref in OR['Fees and Balances']:
 bid=r['Bank ID'];oid=r['Unique Fee ID'];cc,_=curr(r['Currency'])
 pid=decision('Original Fees and Balances',oid,bid,r['Product Name'],r['Product ID'],cc,ref)
 sk=cite('BASE',r,r['Official Source URL'])
 fields=[(r['Fee Name'],r['Fee Amount / Schedule'])]+[(f,r[f]) for f in ['Minimum Opening Deposit','Maintaining Balance','Minimum Balance to Earn Interest']]
 for field,value in fields:
  claim('BASE',ref,oid,bid,pid,field,value,sk,'Original workbook fee row'+ref.rsplit('|',1)[1],
   r['Verification Status'],currency=r['Currency'],basis=r['Charging Frequency'],conditions=r['Fee Conditions'],
   effective=r['Effective Date'],access=r['Access Date'],extra={'Original_Product_ID':r['Product ID'],'Original_Product_Name':r['Product Name']})
for r,ref in OR['Loan Product Details']:
 bid=r['Bank ID'];oid=r['Loan ID']
 pid=decision('Original Loan Details',oid,bid,r['Official Loan Product Name'],None,None,ref)
 sk=cite('BASE',r,r['Official Source URL'])
 for field in ['Minimum Loan Amount','Maximum Loan Amount','Minimum Loan Term','Maximum Loan Term','Interest Rate','Eligibility','Documentary Requirements','Collateral Requirements','Processing Fees']:
  claim('BASE',ref,oid,bid,pid,field,r[field],sk,'Original loan category disclosure',r['Verification Status'],basis=r['Interest Rate Type'],
   effective=r['Effective Date'],access=r['Last Verification Date'],scope='BANK_LOAN_CATEGORY_ONLY',conditions=r['Loan Category'],
   extra={'Original_Product_Name':r['Official Loan Product Name']})
for r,ref in OR['Product Catalog']:
 pid=r['Unique Product ID'];sk=cite('BASE',r,r['Official Product URL'])
 for field in ['Minimum Opening Deposit','Maintaining Balance','Interest Rate','Applicable Fees','Eligibility Requirements','Documentary Requirements']:
  claim('BASE',ref,pid,r['Bank ID'],pid,field,r[field],sk,'Original catalog row',r['Product Status'],currency=r['Currency'],access=r['Last Verification Date'])
for r,ref in OR['Historical Offers']:
 claim('BASE',ref,r['Historical ID'],r['Bank ID'],r.get('Product ID') if validpid(r.get('Product ID')) else None,
 'Historical offer',r['Historical / Promo Disclosure'],cite('BASE',r,r['Source URL']),'Historical Offers worksheet',
 verification='HISTORICAL_ORIGINAL_REFERENCE',temporal='HISTORICAL',access=r['Recorded Date'])

# Claim evidence is ingested once; phase summary views are not re-imported as duplicate facts.
for phase,folder in [('P3',P3),('P4',P4)]:
 for r,ref in load_table(phase,folder,'claim_evidence'):
  pid=r['Product ID'];bid=r['Bank ID'];assert pid is None or (pid in PM and PM[pid]['Bank_ID']==bid)
  claim(phase,ref,r['Claim ID'],bid,pid,r['Field'],r.get('Value Original',r.get('Value')),cite(phase,r,r['Source URL']),r.get('Evidence Locator'),
   r.get('Verification',r.get('Verification Status')),r.get('Offer / Temporal Kind',r.get('Currentness')),
   basis=r.get('Rate / Fee Basis'),conditions=r.get('Variant / Conditions'),effective=r.get('Effective Date'),access=r.get('Access Date'),scope='PRODUCT' if pid else 'BANK_LEVEL_DISCLOSURE_NO_PRODUCT')
 for r,ref in load_table(phase,folder,'product_terms_variants' if phase=='P3' else 'rate_balance_variants'):
  variants.append({'Variant_ID':hid('V6-',phase,ref),'Phase':phase,'Product_ID':r['Product ID'],'Bank_ID':r['Bank ID'],
   'Variant':r.get('Variant'),'Original_Columns':r.get('Columns'),'Original_Values':r.get('Values',r.get('Cells Original')),
   'Basis':r.get('Rate / Fee Basis'),'Source_ID_Original':r.get('Source ID'),'Evidence_Locator':r.get('Evidence Locator',r.get('Evidence')),
   'Raw_Ref':ref,'Status':'PRESERVED_VARIANT_LABELS_NO_FORCED_CELL_ASSOCIATION'})
# Phase5 already has structured monetary fields; carry their exact bounds and bases.
for tab,idfield in [('Product_Facts','Fact_ID'),('All_Rate_Records','Rate_ID'),('Fee_Records','Fee_ID')]:
 for i,r in enumerate(m5[tab],1):
  ref=rawrow('P5',tab,i,r,(P5/(tab+'.json')).relative_to(ROOT).as_posix())
  field=r.get('Field','Interest Rate' if tab=='All_Rate_Records' else r.get('Fee_Type'))
  val=r.get('Value',r.get('Rate_Percent'))
  ex={'Channel':r.get('Channel'),'Customer_Type':r.get('Customer_Type'),'Balance_From':r.get('Balance_From'),'Balance_To':r.get('Balance_To'),
   'Eligible_Balance_Cap':r.get('Eligible_Balance_Cap'),'Tenor':r.get('Tenor'),'Tier_Application':r.get('Tier_Application'),
   'Gross_Or_Net':r.get('Gross_Or_Net'),'Unit':r.get('Unit'),'Promo_Start':r.get('Promo_Start'),'Promo_End':r.get('Promo_End')}
  row=claim('P5',ref,r[idfield],r['Bank_ID'],r['Product_ID'],field,val,cite('P5',r,r['Source_URL']),r.get('Evidence_Locator'),
   r['Verification_Status'],r.get('Rate_Kind'),currency=r.get('Currency',PM[r['Product_ID']].get('Currency')),basis=r.get('Rate_Basis',r.get('Unit')),
   conditions=r.get('Conditions'),effective=r.get('Effective_Date'),expiry=r.get('Promo_End'),access=r.get('Access_Date'),extra=ex)
  if tab=='All_Rate_Records':
   # Annual APR, EIR and monthly add-on remain distinct and are not recomputed.
   bas=r['Rate_Basis'];row['Financial_Basis']=bas
   row['Rate_Period']='PER_MONTH' if 'MONTHLY' in bas else 'PER_ANNUM' if 'ANNUAL' in bas else 'NOT_DISCLOSED'
  if tab=='Fee_Records':row['Attribute']='FEE';row['Fee_Type']=r['Fee_Type']
for i,r in enumerate(m5['Service_Availability'],1):
 ref=rawrow('P5','Service_Availability',i,r,(P5/'Service_Availability.json').relative_to(ROOT).as_posix())
 services.append({'Service_ID':hid('SVC6-','P5',r['Service_ID']),'Phase':'P5','Bank_ID':r['Bank_ID'],'Product_ID':r['Product_ID'],
 'Service_Category':cat(r['Service']),'Service_Label':r['Service'],'Availability':r['Availability_Status'],'Scope':r['Scope'],'Notes':r['Notes'],
 'Source_Key':cite('P5',r,r['Source_URL']),'Evidence_Locator':r['Evidence_Locator'],'Raw_Ref':ref})
# Existing bank-level service flags and loan categories remain bank/category evidence.
for tab,exclude in [('Service Availability',9),('Loan Types',4)]:
 for r,ref in OR[tab]:
  fields=list(r)[exclude:]
  stop='Official Website' if tab=='Service Availability' else 'Official Source URL'
  for field in fields:
   if field==stop:break
   value=r[field];sk=cite('BASE',r,r.get('Official Service Source URL',r.get('Official Source URL')))
   services.append({'Service_ID':hid('SVC6-',tab,ref,field),'Phase':'BASE','Bank_ID':r['Bank ID'],'Product_ID':None,
   'Service_Category':cat(field),'Service_Label':field,'Availability':txt(value),'Scope':'BANK_LEVEL_OR_CATEGORY_REFERENCE_ONLY',
   'Notes':'Not inferred as named product availability','Source_Key':sk,'Evidence_Locator':tab+' original row','Raw_Ref':ref})
for phase,folder,fn in [('P3',P3,'requirements_matrix_441'),('P4',P4,'bank_requirement_matrix_460')]:
 for r,ref in load_table(phase,folder,fn):
  # Keep category-level evidence in a distinct table; product membership is not universal availability.
  services.append({'Service_ID':hid('SVC6-',phase,ref),'Phase':phase,'Bank_ID':r['Bank ID'],'Product_ID':None,
  'Service_Category':cat(r.get('Requirement Name',r.get('Requirement'))),'Service_Label':r.get('Requirement Name',r.get('Requirement')),
  'Availability':r.get('Evidence Status',r.get('Status')),'Scope':'REQUIREMENT_RESEARCH_EVIDENCE_NOT_CURRENT_AVAILABILITY',
  'Notes':r.get('Action',r.get('Next Action')),'Source_Key':None,'Evidence_Locator':'Related product IDs: '+str(r.get('Product IDs')),'Raw_Ref':ref})
# BSP issuer/rail/client fees are not assigned to a savings product without evidence.
for fn in ['bda_products','demand_regulatory_listings','transfer_fees','credit_card_undated_reference']:
 for r,ref in load_table('P2',P2,fn):
  bid=r['Bank_ID'];sk=cite('P2',r,r['Source_URL'])
  if bid not in banks:
   outside.append({'Phase':'P2','Dataset':fn,'Original_Evidence_ID':r['Evidence_ID'],'Source_Institution':r['Source_Bank'],
   'Disposition':'OUTSIDE_OR_UNMATCHED_CANONICAL_MASTER_NO_BANK_ID_CREATED','Raw_Ref':ref})
   continue
  if fn=='bda_products':
   pid,ms,cs,why=map_product(bid,r['Product_Name'],r.get('Product_ID'))
   mapping.append({'Mapping_ID':hid('MAP6-','P2',r['Evidence_ID']),'Dataset':'BSP BDA','Original_Record_ID':r['Evidence_ID'],
    'Bank_ID':bid,'Original_Product_Name':r['Product_Name'],'Original_Product_ID':r.get('Product_ID'),'Was_Previously_Unmapped':not validpid(r.get('Product_ID')),
    'Product_ID':pid,'Mapping_Status':ms,'Candidate_Product_IDs_REVIEW_ONLY':'; '.join(cs),'Evidence_Or_Reason':why,'Financial_Verification_Changed_By_Mapping':False,'Raw_Ref':ref})
   services.append({'Service_ID':hid('SVC6-','P2',r['Evidence_ID']),'Phase':'P2','Bank_ID':bid,'Product_ID':pid,'Service_Category':'DEPOSIT_BASIC',
   'Service_Label':r['Product_Name'],'Availability':r['Availability'],'Scope':'BSP_BDA_LISTING_AS_OF_DATE_NOT_A_PRODUCT_TERMS_SHEET',
   'Notes':'BSP category-wide caps not applied as exact product balances','Source_Key':sk,'Evidence_Locator':'PDF page'+str(r['Page']),'Raw_Ref':ref})
  elif fn=='demand_regulatory_listings':
   services.append({'Service_ID':hid('SVC6-','P2',r['Evidence_ID']),'Phase':'P2','Bank_ID':bid,'Product_ID':None,'Service_Category':'DEPOSIT_CHECKING',
   'Service_Label':'Demand deposit regulatory authority','Availability':r['Regulatory_Status'],'Scope':'REGULATORY_AUTHORIZATION_NOT_CONFIRMED_PRODUCT',
   'Notes':r['Scope'],'Source_Key':sk,'Evidence_Locator':'PDF page'+str(r['Page']),'Raw_Ref':ref})
  else:
   isfee=fn=='transfer_fees'
   field=(str(r['Rail'])+' outgoing transfer fee') if isfee else r['Metric']
   value=r['Fee_Original'] if isfee else r['Value_Original']
   verification=r['Verification'] if isfee else ('NOT_APPLICABLE' if r['Value_Status']=='NOT_APPLICABLE_REPORTED' else 'UNDATED_REFERENCE_NOT_VERIFIED')
   scope='BANK_RAIL_CLIENT_CHANNEL' if isfee else 'CARD_ISSUER_REFERENCE_NOT_CARD_PRODUCT'
   row=claim('P2',ref,r['Evidence_ID'],bid,None,field,value,sk,'PDF page '+str(r.get('Page'))+'; table/column '+str(r.get('PDF_Column',r.get('Issuer_Column'))),
    verification,temporal='BSP_AS_OF_'+str(r['Document_As_Of']),currency=r.get('Currency'),conditions=r.get('Conditions',r.get('Scope')),
    effective=r.get('Effective_Date'),access=r.get('Access_Date'),scope=scope,
    extra={'Channel':r.get('Channel'),'Client':r.get('Client'),'Rail':r.get('Rail'),'Source_AsOf':r['Document_As_Of'],
    'Fee_Kind_Original':r.get('Fee_Kind'),'Original_Value_Status':r.get('Value_Status')})
   if isfee:
    row['Attribute']='FEE';row['Fee_Type']='TRANSFER_OUTGOING';row['Fee_Frequency']='PER_TRANSACTION'
    row['Numeric_Value']=r['Fee_Min'] if r.get('Fee_Min')==r.get('Fee_Max') else None
    row['Numeric_Min']=r.get('Fee_Min');row['Numeric_Max']=r.get('Fee_Max')
    if r['Fee_Kind']=='MALFORMED_NUMERIC':row['Value_State']='UNVERIFIED'
    if r['Fee_Kind']=='SERVICE_UNAVAILABLE':row['Value_State']='NOT_APPLICABLE'
   else:
    row['Attribute']='FEE' if any(x in str(field).lower() for x in ['fee','charge','rate','finance']) else 'CARD_ISSUER_DISCLOSURE'
    row['Value_State']='NOT_APPLICABLE' if r['Value_Status']=='NOT_APPLICABLE_REPORTED' else 'UNVERIFIED'

# Focused official evidence confirms product identities, but divergent undated page captures cannot set a resolved quote.
security_text=(RAW/'WEB_004_security_rate_tables.txt').read_text(encoding='utf-8')
security_rows=[]
for line in security_text.splitlines():
 m=re.match(r'L(21[2-6]|25[34]):\s*(.*)',line)
 if m:
  cells=[c.strip() for c in m[2].split('|')]
  security_rows.append({'Line':int(m[1]),'Cells':cells})
assert len(security_rows)==7,'Expected five PesoTD and twoSecureGoals browser table rows'
for sr in security_rows:
 istd=sr['Line']<250;pid=security_td if istd else security_sg
 terms=['OVERNIGHT','1_WEEK','2_WEEKS','3_WEEKS','1_MONTH','2_MONTHS','3_MONTHS','6_MONTHS','12_MONTHS','2_YEARS','3_YEARS','4_YEARS','5_YEARS','7_YEARS'] if istd else [f'{i}_YEARS' for i in range(1,11)]
 ref=rawrow('P6','Security_Official_Table',sr['Line'],sr,(RAW/'WEB_004_security_rate_tables.txt').relative_to(ROOT).as_posix())
 for term,cell in zip(terms,sr['Cells'][1:]):
  if not re.fullmatch(r'\d+(?:\.\d+)?%',cell):continue
  claim('P6',ref,str(sr['Line'])+'-'+term,'SB-041',pid,'Interest Rate',cell,'P6|WB-SEC-RATES','Browser official L'+str(sr['Line']),
   verification='CONFLICTING_UNDATED_SOURCE_VERSIONS',temporal='INDICATIVE_SOURCE_VERSION_CONFLICT',currency='PHP',basis='PER_ANNUM',
   conditions='Individual clients; balance '+sr['Cells'][0]+'; term '+term+'; source search capture and opened page disagree; effective date undisclosed',
   access=DATE,extra={'Tenor':term,'Balance_Tier_Original':sr['Cells'][0],'Financial_Basis':'INDICATIVE_ANNUAL_RATE','Client':'Individual'})

# Consolidate inherited issues without representing prior proposed treatments as actual resolutions.
for r,ref in OR['Validation']:
 issues.append({'Issue_ID':hid('ISS6-','BASE',ref),'Phase':'BASE','Bank_ID':r['Bank ID'],'Product_ID':r.get('Product ID') if validpid(r.get('Product ID')) else None,
 'Topic':r['Affected Field'],'Finding':r['Issue Description'],'Prior_Treatment':r['Resolution'],'Status':'INHERITED_REVIEW_ITEM','Raw_Ref':ref})
for phase,folder,fn in [('P2',P2,'unresolved_issues'),('P3',P3,'unresolved_issues'),('P4',P4,'unresolved_issues')]:
 for r,ref in load_table(phase,folder,fn):
  issues.append({'Issue_ID':hid('ISS6-',phase,ref),'Phase':phase,'Bank_ID':r.get('Bank ID'),'Product_ID':r.get('Product ID'),
   'Topic':r.get('Topic',r.get('Issue')),'Finding':r.get('Details',r.get('Issue')),'Prior_Treatment':r.get('Disposition'),
   'Status':'INHERITED_REVIEW_ITEM','Raw_Ref':ref})
for i,r in enumerate(m5['Conflicts'],1):
 ref=rawrow('P5','Conflicts',i,r,(P5/'Conflicts.json').relative_to(ROOT).as_posix())
 issues.append({'Issue_ID':hid('ISS6-','P5',ref),'Phase':'P5','Bank_ID':r['Bank_ID'],'Product_ID':None,'Topic':r['Field'],
  'Finding':r['Finding'],'Prior_Treatment':r['Treatment'],'Status':'UNRESOLVED_OR_QUALIFIED_PRIOR_SOURCE_CONFLICT','Raw_Ref':ref})
issues.append({'Issue_ID':'ISS6-SECURITY-VERSIONS','Phase':'P6','Bank_ID':'SB-041','Product_ID':None,'Topic':'Indicative TD rates',
 'Finding':'Official search capture gives1month1.43% in lowest bracket; opened official table gives0.57%; original workbook1.31%. No applicable effective date establishes one offered quote.',
 'Prior_Treatment':'Product IDs linked; all differing snapshots preserved. Do not select one numeric current offer.','Status':'UNRESOLVED_SOURCE_VERSION_CONFLICT',
 'Raw_Ref':None})
issues.append({'Issue_ID':'ISS6-REGULATORY-PRODUCT-SCOPE','Phase':'P6','Bank_ID':None,'Product_ID':None,'Topic':'BSP issuer/rail/channel fees',
 'Finding':'BSP transfer/client and card-issuer schedules do not identify specific deposit/card products.',
 'Prior_Treatment':'Keep bank/issuer scope and nullProductID; do not distribute fees to allproducts.','Status':'SCOPE_RESTRICTION_NOT_MISSING_ID_ERROR','Raw_Ref':None})

scope_resolutions=[]
def scoped_resolution(r,action,reason):
 scope_resolutions.append({'Resolution_ID':hid('RES6-SCOPE-',r['Record_ID'],action),'Original_Record_ID':r['Original_Record_ID'],
 'Old_Record_ID':r['Record_ID'],'Supported_Record_ID':r['Record_ID'],'Product_ID':r['Product_ID'],'Action':action,
 'Effective_Date':r['Effective_Date'],'Reason':reason,'No_Inferred_Effective_Date':not bool(r['Effective_Date'])})
# Restore currency context explicitly supplied by archived tables. Do not infer from bank location.
for r in claims:
 if r['Phase']!='P4' or r['Currency'] or r['Currency_Status']=='MULTI_CURRENCY_SCHEDULE':continue
 mt=re.search(r'HTML table (\d+), row',r.get('Evidence_Locator') or '')
 if not mt:continue
 sid=SM[r['Source_Key']]['Original_Source_ID'];tf=ROOT/'datasets/02_Raw_Extracted_Data/Phase_04_Major_Banks'/(sid+'_tables.json')
 if not tf.exists():continue
 ts=rd(tf);number=int(mt[1])
 if number>len(ts):continue
 cc,cr=curr(enc(ts[number-1]['Rows']))
 if cc:
  r['Currency']=cc;r['Currency_Status']='EXPLICIT_ARCHIVED_TABLE_DENOMINATION'
  scoped_resolution(r,'CURRENCY_RECOVERED_FROM_OFFICIAL_TABLE','Same archived table explicitly denominates balances in '+cc+'; values and rate period unchanged')
for r in claims:
 if r['Phase']=='P4' and r['Original_Record_ID'] in ['P4C-001809','P4C-001810','P4C-001811','P4C-001812','P4C-001813']:
  target=metro_one if r['Original_Record_ID'] in ['P4C-001809','P4C-001810','P4C-001811'] else metro_regular
  old=r['Product_ID'];r['Original_Product_ID']=old;r['Product_ID']=target;r['Product_Name']=PM[target]['Official_Product_Name']
  r['Conditions']='Official product section: '+r['Product_Name'];r['Parent_Product_ID']=old
  scoped_resolution(r,'NAMED_CHILD_PRODUCT_SCOPE_RESTORED','Archived official page C49–55 AccountOne vs C56–60 Regular Checking; amounts are distinct product requirements, not conflicting prices')
  log('Product_Scope_Correction',r['Record_ID'],r['Raw_Ref'],{'Product_ID':old},r,['OFFICIAL_PAGE_SECTION_PRODUCT_DISAMBIGUATION'])
# The same Maxi-Saver family includes PHP and USD variants; retain one family ID with explicit currency rows.
PM['PRD-0285']['Product_Level']='MULTI_CURRENCY_PRODUCT_FAMILY'
hy=next(r for r in claims if r['Phase']=='P4' and r['Original_Record_ID']=='P4C-001162')
assert 'USD2,000' in hy['Raw_Value'] and 'for2years' in hy['Raw_Value'] and 'USD10,000 for3years' in hy['Raw_Value']
for r in claims:
 if r['Phase']=='BASE' and r['Original_Record_ID'] in ['FEE-0073','FEE-0074'] and r['Attribute']=='OPENING_BALANCE':
  related='USD2,000–9,999.99 for2years' if r['Numeric_Value']==2000 else 'minimumUSD10,000 for3years'
  r['Conditions']='Original tenor was undisclosed. Value corresponds to related published bracket '+related+'; no universal minimum or original tenor is inferred.'
  r['Related_Published_Variant_REVIEW_ONLY']=related
  scoped_resolution(r,'APPARENT_DIFFERENCE_EXPLAINED_BY_OFFICIAL_TENOR_SCHEDULE','Verified related schedule'+hy['Original_Record_ID']+' supplies tenor-specific minima; original row remains unverified because its tenor was not supplied')
for amount,upper,tenor in [(2000,9999.99,'2_YEARS'),(10000,None,'3_YEARS')]:
 r=claim('P6',hy['Raw_Ref'],hy['Original_Record_ID']+'-'+tenor,hy['Bank_ID'],hy['Product_ID'],'Minimum Opening Deposit','USD '+str(amount),hy['Source_Key'],hy['Evidence_Locator'],
  verification='OFFICIAL_PUBLISHED_STRUCTURED_FROM_VERIFIED_SOURCE',currency='USD',basis='PLACEMENT_AMOUNT',
  conditions='Published HYUSDTD '+tenor+' placement bracket; applicability date not independently disclosed',access=hy['Access_Date'],
  extra={'Tenor':tenor,'Balance_From':amount,'Balance_To':upper,'Derived_From_Record_ID':hy['Record_ID']})
 scoped_resolution(r,'STRUCTURED_TENOR_SPECIFIC_MINIMUM','Exact two-tenor wording in archived official PDF; no exchange-rate conversion or invented maximum')
# Standardize financial semantics without converting periods or currencies.
def fee_type(r):
 s=((r.get('Field') or '')+' '+(r.get('Channel') or '')).lower()
 for pats,label in [
 (['instapay'],'TRANSFER_INSTAPAY'),(['pesonet'],'TRANSFER_PESONET'),(['annual','membership'],'CARD_MEMBERSHIP'),
 (['processing','admin'],'LOAN_PROCESSING_ADMIN'),(['late','penalt'],'LATE_PAYMENT_PENALTY'),
 (['pretermin','early termin','early cancel'],'EARLY_TERMINATION'),(['dormancy'],'DORMANCY'),
 (['maintenan','below adb'],'MAINTENANCE_ADB'),(['documentary stamp'],'DOCUMENTARY_STAMP_TAX'),
 (['atm'],'ATM'),(['replacement','issuance'],'CARD_ISSUE_REPLACEMENT')]:
  if any(p in s for p in pats):return label
 return 'PUBLISHED_FEE_SCHEDULE'
for r in claims:
 if r['Attribute']=='FEE':
  r['Fee_Type']=fee_type(r)
  if r.get('Unit') and not r.get('Fee_Frequency'):r['Fee_Frequency']=period(r['Unit'])
 if r['Attribute']=='INTEREST_RATE' and not r.get('Unit'):r['Unit']='PERCENT_AS_PUBLISHED'
 elif r['Attribute'] in ['OPENING_BALANCE','MAINTAINING_BALANCE','MIN_EARNING_BALANCE','LOAN_AMOUNT'] and not r.get('Unit'):
  r['Unit']='CURRENCY_AMOUNT' if r['Currency'] else 'DENOMINATION_NOT_ESTABLISHED'
 if r['Value_State']=='VERIFIED' and any(t in str(r['Temporal_Status']).upper() for t in ['BONUS','PROMO','CONDITIONAL']):
  r['Use_Restriction']='CONDITIONAL_OR_PROMOTIONAL_NOT_UNCONDITIONAL_REGULAR'
 else:r['Use_Restriction']='SOURCE_VERIFIED_NOT_OFFER_GUARANTEE'
 if r['Bank_ID']=='SB-041' and r['Product_ID'] in [security_td,security_sg] and r['Attribute']=='INTEREST_RATE':
  r['Value_State']='CONFLICTING';r['Conflict_Group']='CF6-SECURITY-VERSIONS';r['Resolution']='Unresolved undated official snapshot differences; do not select a current numeric offer'
for r in services:
 a=(txt(r['Availability']) or '').lower()
 if r['Scope'].startswith('REGULATORY'):st='REGULATORY_AUTHORITY_ONLY'
 elif any(x in a for x in ['temporarily_unavailable','temporarily unavailable']):st='TEMPORARILY_UNAVAILABLE'
 elif any(x in a for x in ['planned','soon','forthcoming']):st='PLANNED_NOT_ACTIVE_CONFIRMED'
 elif any(x in a for x in ['early_access','early access','beta','selected','eligibility']):st='CONDITIONAL_ELIGIBILITY'
 elif a.startswith(('yes','available','published_available','bsp_listed')):st='PUBLISHED_OR_REPORTED_AVAILABLE_SEE_SCOPE'
 elif a.startswith('no') and not a.startswith('not'):st='REPORTED_UNAVAILABLE_NOT_INDEPENDENT_NEGATIVE_PROOF'
 elif 'not applicable' in a:st='NOT_APPLICABLE'
 else:st='RESEARCH_EVIDENCE_OR_UNVERIFIED'
 r['Availability_Standard']=st
 r['Bank_Name']=banks[r['Bank_ID']]['Official Bank Name'];r['Classification']=banks[r['Bank_ID']]['Bank Type']
 log('Services',r['Service_ID'],r['Raw_Ref'],{'Availability':r['Availability']},r,['CANONICAL_BANK','SERVICE_TAXONOMY','AUTHORIZATION_NOT_AVAILABILITY','RAW_STATUS_RETAINED'])

# Exact duplicates require matching value, field, scope, conditions, dates and identical evidence bytes.
dups=[];seen={}
for r in claims:
 sk=SM[r['Source_Key']]
 fp=enc([r['Bank_ID'],r['Product_ID'],r.get('Original_Product_Name',r.get('Product_Name')),r['Record_Scope'],r['Attribute'],r['Field'],r['Standardized_Text'],r['Currency'],
 r['Financial_Basis'],r['Conditions'],r['Effective_Date'],r['Expiration_Date'],r.get('Tenor'),r.get('Balance_From'),r.get('Balance_To'),
 r['Temporal_Status'],r['Value_State'],r.get('Channel'),r.get('Client'),r.get('Customer_Type'),r.get('Rail'),r.get('Source_AsOf'),r.get('Promo_Start'),r.get('Tier_Application'),
 sk.get('Archive_SHA256') or sk.get('Official_URL')])
 if fp in seen:
  r['Duplicate_Of']=seen[fp]['Record_ID']
  dups.append({'Duplicate_ID':r['Record_ID'],'Canonical_Record_ID':r['Duplicate_Of'],'Kind':'EXACT_SEMANTIC_AND_EVIDENCE_DUPLICATE',
  'Action':'Retained in all-records and raw audit; excluded from analytical views','Raw_Ref':r['Raw_Ref']})
 else:seen[fp]=r

resolutions=list(scope_resolutions)
def resolve_legacy(oid,target_name,value,explanation,temporal='REGULAR'):
 legacy=[r for r in claims if r['Phase']=='BASE' and r['Original_Record_ID']==oid and r['Attribute']=='INTEREST_RATE']
 target=[r for r in claims if r['Phase']=='P5' and r['Product_ID']==byname(legacy[0]['Bank_ID'],target_name) and r['Numeric_Value']==value and r['Value_State']=='VERIFIED' and temporal in str(r['Temporal_Status'])]
 if not target:return
 for old in legacy:
  old['Resolution']='Original legacy figure retained; verified evidence preferred in source-verified view. '+explanation
  resolutions.append({'Resolution_ID':hid('RES6-',old['Record_ID']),'Original_Record_ID':oid,'Old_Record_ID':old['Record_ID'],
  'Supported_Record_ID':target[0]['Record_ID'],'Product_ID':target[0]['Product_ID'],'Action':'PREFER_VERIFIED_EVIDENCE_KEEP_LEGACY_UNVERIFIED',
  'Effective_Date':target[0]['Effective_Date'],'Reason':explanation,'No_Inferred_Effective_Date':not bool(target[0]['Effective_Date'])})
resolve_legacy('RT-0342','Tonik Account',.1,'Official base account table supports0.1%; original1% was unverified. This is evidence prioritization, not proof of an undisclosed change date.')
# Historical supersession can only be dated when the source expressly provides the new applicability.
for r in claims:
 if r['Phase']=='P5' and r['Original_Record_ID'] in [x['Rate_ID'] for x in m5['All_Rate_Records'] if x['Verification_Status']=='SUPERSEDED']:
  targets=[q for q in claims if q['Phase']=='P5' and q['Product_ID']==r['Product_ID'] and q['Effective_Date']=='2026-08-24' and q['Value_State']=='VERIFIED' and q['Attribute']=='INTEREST_RATE']
  if targets:
   r['Resolution']='Explicit24Aug2026new-booking schedule supersedes14Feb2026FAQ; existing contracts retain booking terms'
   resolutions.append({'Resolution_ID':hid('RES6-',r['Record_ID']),'Original_Record_ID':r['Original_Record_ID'],'Old_Record_ID':r['Record_ID'],
   'Supported_Record_ID':targets[0]['Record_ID'],'Product_ID':r['Product_ID'],'Action':'EXPLICIT_DATED_NEW_BOOKING_SUPERSESSION',
   'Effective_Date':'2026-08-24','Reason':r['Resolution'],'No_Inferred_Effective_Date':False})
# Find financial conflicts only at identical fully specified contexts, never compare unlike tiers or bases.
groups=defaultdict(list)
for r in claims:
 if not r['Product_ID'] or r['Numeric_Value'] is None or r['Duplicate_Of'] or r['Attribute'] not in ['INTEREST_RATE','FEE','OPENING_BALANCE','MAINTAINING_BALANCE']:continue
 context=(r['Product_ID'],r['Attribute'],r['Field'],r['Currency'],r['Financial_Basis'],r['Conditions'],r.get('Tenor'),r.get('Balance_From'),r.get('Balance_To'),r['Effective_Date'],r.get('Original_Product_Name'))
 groups[context].append(r)
conflicts=[]
for ctx,rs in groups.items():
 if len({r['Numeric_Value'] for r in rs})<=1:continue
 gid=hid('CF6-',enc(ctx))
 # Different effective dates are not grouped. Same-date disagreement is not resolved by collection recency.
 conflicts.append({'Conflict_Group':gid,'Bank_ID':rs[0]['Bank_ID'],'Product_ID':rs[0]['Product_ID'],
 'Attribute':rs[0]['Attribute'],'Record_IDs':'; '.join(r['Record_ID'] for r in rs),'Values':enc([r['Numeric_Value'] for r in rs]),
 'Context':enc(ctx),'Status':'UNRESOLVED_SCOPE_OR_VALUE_DISAGREEMENT','Decision':'Retain all; incomplete customer/tenor context may explain difference. No source date/authority resolves applicability.'})
 for r in rs:r['Conflict_Group']=gid;r['Value_State']='CONFLICTING';r['Resolution']='Quarantined numeric disagreement; missing customer/tenor details may explain difference, no forced selection'
conflicts.append({'Conflict_Group':'CF6-SECURITY-VERSIONS','Bank_ID':'SB-041','Product_ID':None,'Attribute':'INTEREST_RATE',
 'Record_IDs':'; '.join(r['Record_ID'] for r in claims if r['Conflict_Group']=='CF6-SECURITY-VERSIONS'),
 'Values':'Original workbook + conflicting official page/search snapshots','Context':'PesoTD/SecureGoals, matched bank/product identities but effective dates absent',
 'Status':'UNRESOLVED_UNDATED_SOURCE_VERSIONS','Decision':'Do not overwrite original values or choose a current quote'})
# Registry identity duplicates are flagged, never silently collapsed across distinct assigned IDs.
namegroups=defaultdict(list)
for p in products:
 # Only an exact normalized name after optional bank branding removal produces a review candidate.
 n=key(p['Official_Product_Name'])
 for prefix in ['cbs','psbank','landbank','rcbc','cbc']:
  if n.startswith(prefix) and len(n)>len(prefix)+5:n=n[len(prefix):];break
 n=re.sub(r'(savings)?account$','',n)
 if p['Service_Category']=='DEPOSIT_SAVINGS':n=re.sub(r'savings$','',n)
 namegroups[(p['Bank_ID'],n,p['Service_Category'])].append(p)
product_dups=[]
for (bid,n,category),ps in namegroups.items():
 if len(ps)>1:
  product_dups.append({'Review_Group':hid('PD6-',bid,n,category),'Bank_ID':bid,'Product_IDs':'; '.join(p['Product_ID'] for p in ps),
  'Names':'; '.join(p['Official_Product_Name'] for p in ps),'Decision':'POTENTIAL_ALIAS_NOT_MERGED_WITHOUT_IDENTITY_PROOF'})
# A final audit event records every finalized row after status/duplicate/conflict handling.
declared=defaultdict(list)
for r in claims:
 if r['Value_State']=='CONFLICTING' and not r['Conflict_Group']:declared[(r['Bank_ID'],r['Product_ID'],r['Attribute'],r['Field'])].append(r)
for ctx,rs in declared.items():
 gid=hid('CF6-DECLARED-',enc(ctx))
 conflicts.append({'Conflict_Group':gid,'Bank_ID':ctx[0],'Product_ID':ctx[1],'Attribute':ctx[2],'Record_IDs':'; '.join(r['Record_ID'] for r in rs),
 'Values':enc([r['Raw_Value'] for r in rs]),'Context':enc(ctx),'Status':'SOURCE_DECLARED_CONFLICT_RETAINED','Decision':'No authoritative effective-date resolution in collected evidence; retained/quarantined'})
 for r in rs:r['Conflict_Group']=gid;r['Resolution']=r['Resolution'] or 'Prior source conflict retained; see inherited issues and original source evidence'
for s in sources:
 s['Publication_Date'],s['Publication_Date_Precision']=date_norm(s['Publication_Date_Original'])
 s['Source_AsOf'],s['AsOf_Precision']=date_norm(s['Source_AsOf_Original'])
for r in claims:log('Finalized_Claims',r['Record_ID'],r['Raw_Ref'],{'Raw_Value':r['Raw_Value']},r,['FINAL_SCOPE','FINAL_STATUS','DUPLICATE_DISPOSITION','CONFLICT_DISPOSITION','ALL_PRIOR_VALUES_RETAINED'])

# Bank aliases are a record of observed mappings, not a license for fuzzy identity assignment.
aliases=[];known_alias=set()
for b,r in banks.items():
 for name in [r['Official Bank Name'],r.get('Registered/Legal Bank Name')]:
  if name and (b,key(name)) not in known_alias:
   known_alias.add((b,key(name)));aliases.append({'Bank_ID':b,'Observed_Name':name,'Canonical_Name':r['Official Bank Name'],'Basis':'CANONICAL_MASTER','Raw_Ref':None})
for rr in raw:
 v=json.loads(rr['Raw_Values_JSON']);bid=v.get('Bank_ID',v.get('Bank ID'))
 if bid not in banks:continue
 for field in ['Bank Name','Bank_Name','Official Bank Name','Source_Bank']:
  nm=v.get(field)
  if nm and (bid,key(nm)) not in known_alias:
   known_alias.add((bid,key(nm)));aliases.append({'Bank_ID':bid,'Observed_Name':nm,'Canonical_Name':banks[bid]['Official Bank Name'],'Basis':'EXISTING_EXPLICIT_BANK_ID_MAPPING','Raw_Ref':rr['Raw_Ref']})
unique_claims=[r for r in claims if not r['Duplicate_Of']]
mapmetrics=[]
for dataset in ['Original Interest Rates','Original Fees and Balances','Original Loan Details','BSP BDA']:
 rs=[r for r in mapping if r['Dataset']==dataset];previous=[r for r in rs if r['Was_Previously_Unmapped']]
 mapmetrics.append({'Dataset':dataset,'Original_Rows':len(rs),'Previously_Unmapped':len(previous),
 'New_Supported_Product_Links':sum(bool(r['Product_ID']) for r in previous),'Still_Unmapped_From_Original_Cohort':sum(not r['Product_ID'] for r in previous),
 'Existing_Links_Retained_Or_Corrected':sum(not r['Was_Previously_Unmapped'] and bool(r['Product_ID']) for r in rs),
 'Existing_Aggregate_Links_Withdrawn':sum(not r['Was_Previously_Unmapped'] and not r['Product_ID'] for r in rs),
 'Important':'Identity linkage does not validate an undisclosed or unsupported financial value'})
statuscounts=Counter(r['Value_State'] for r in unique_claims)
dictionary=[
 {'Field':'Value_State','Definition':'VERIFIED = official published content supported, not guaranteed currently bookable; HISTORICAL, UNVERIFIED, NOT_APPLICABLE, NOT_PUBLICLY_DISCLOSED and CONFLICTING are separate states.'},
 {'Field':'Raw_Ref / Raw_Records','Definition':'Every normalized fact and mapping points to an immutable JSON source-row snapshot; original workbook and full prior evidence also preserved.'},
 {'Field':'Rate_Period / Financial_Basis','Definition':'No monthly-to-annual conversion; APR, EIR, add-on, gross/net, total promotional rate and bonus increment remain distinct.'},
 {'Field':'Numeric_Value / Numeric_Min / Numeric_Max','Definition':'Single explicit number or simple bounds only. Composite values remain intact as text/schedules; dates/terms are not mistaken for amounts.'},
 {'Field':'Currency','Definition':'ISO code only when denomination is explicit. An unqualified dollar sign or an institution location does not establish USD/PHP. No conversion performed.'},
 {'Field':'Product_ID / Record_Scope','Definition':'Bank/client/channel and regulator/issuer/category disclosures may legitimately have no product ID. Candidate IDs are review-only.'},
 {'Field':'Temporal_Status','Definition':'Source temporal wording retained; an old publication year alone does not prove expiration. Access date does not become product effective date.'},
 {'Field':'Effective_Date_Precision','Definition':'DAY, MONTH, YEAR or QUARTER retained; unknown or ambiguous dates remain blank with their original literal in Raw_Records.'},
 {'Field':'Duplicate_Of','Definition':'Only identical scoped facts with the same evidence hash or citation are excluded from analytical views. All original rows remain in raw/all-records.'},
 {'Field':'Conflict_Group / Resolution','Definition':'Same-context differing values or explicit source conflicts are quarantined. Unlike tiers, tenors, currencies or fee channels are not treated as interchangeable.'},
 {'Field':'Product_ID_Mapping','Definition':'Previously unmapped cohorts are reconciled against original335rates/64fees. A known aggregate link can be withdrawn when it cannot identify a specific product.'},
 {'Field':'Transformation_Audit','Definition':'Record-level events include complete original and standardized values, transformation rule IDs, raw reference and final status/duplicate/conflict disposition.'}]
rules=[
 {'Rule_ID':'CANONICAL_BANK','Policy':'Use existing BankID; names/legal names and classifications from immutable49-bank master. No master/schema changes.'},
 {'Rule_ID':'PRODUCT_ID_PRESERVED','Policy':'Retain all existing product IDs/reservations. Evidence-supported additions use copied Phase5registry above its maximum. No ID renumbering.'},
 {'Rule_ID':'NO_FUZZY_ASSIGNMENT','Policy':'Exact identity/explicit documented alias only. Family scopes labelled; ambiguous variants/bundles remain unmapped.'},
 {'Rule_ID':'NULL_VS_ZERO','Policy':'N/A is not zero. Not disclosed and unverified are distinct. Zero only explicit numeric/no-fee/no-minimum wording in the correct field.'},
 {'Rule_ID':'NO_PERIOD_CONVERSION','Policy':'Never multiply monthly rates by12 or compare loanAPR/EIR to depositp.a. Conditional totals/increments remain separate.'},
 {'Rule_ID':'DATE_PRECISION','Policy':'Normalize only explicit unambiguous dates; never invent an effective date from access, upload, cover or publication metadata.'},
 {'Rule_ID':'DUPLICATE_DISPOSITION','Policy':'Exclude only exact semantic+evidence duplicates from analytical views; retain all original records and lineage.'},
 {'Rule_ID':'CONFLICT_DISPOSITION','Policy':'Prefer authoritative dated evidence where applicability matches. Otherwise quarantine and retain competing originals; collection recency alone is insufficient.'}]
readme=[{'Topic':'Scope','Detail':'Phase6 combines existing workbook and Phase2–5 research into separate outputs. Original inputs and live database unchanged.'},
 {'Topic':'Verification','Detail':'Source-verified content is distinguished from verified current offers. Read conditions, scope, period, dates and unresolved conflicts before any import.'},
 {'Topic':'Product mapping','Detail':'See Mapping_Summary and Product_Mappings for exact335rate/64fee cohort reconciliation, plus withdrawn ambiguous aggregate links.'},
 {'Topic':'Views','Detail':'Claims_All retains every record. Status-specific views exclude exact duplicates. Rates/Fees/Balances/Loan_Details retain all statuses for filtering.'},
 {'Topic':'Raw input','Detail':'All original worksheets retained as raw JSON rows. Earlier/updated raw snapshots are not double-imported as new cleaned financial facts.'},
 {'Topic':'Workbook long text','Detail':'Values exceeding Excel cell limits are referenced as LONGTEXT IDs; complete chunks are in Long_Text. CSV/JSON retain complete strings.'},
 {'Topic':'CSV','Detail':'Standard UTF-8 without BOM, comma delimiter and quoted multiline strings. Blank numeric values are unknown, not zero; use Value_State. Import raw text columns as text.'},
 {'Topic':'Backup','Detail':'datasets/06_Backup/Phase_06_Standardization/E_Services & products_ORIGINAL.xlsx is byte-identical to source workbook.'}]
tables={'Read_Me':readme,'Bank_Master':bankrows,'Bank_Name_Aliases':aliases,'Products':products,'Product_Mappings':mapping,'Mapping_Summary':mapmetrics,
 'Claims_All':claims,'Rates':[r for r in claims if r['Attribute']=='INTEREST_RATE'],
 'Fees':[r for r in claims if r['Attribute']=='FEE'],
 'Balances':[r for r in claims if r['Attribute'] in ['OPENING_BALANCE','MAINTAINING_BALANCE','MIN_EARNING_BALANCE']],
 'Loan_Details':[r for r in claims if (r['Product_ID'] and PM[r['Product_ID']]['Service_Category'].startswith('LOAN_')) or r['Record_Scope']=='BANK_LOAN_CATEGORY_ONLY'],
 'Service_Availability':services,'Product_Variants':variants,'Sources':sources,'Conflict_Register':conflicts,'Prior_And_Scope_Issues':issues,
 'Resolution_Audit':resolutions,'Exact_Duplicates':dups,'Product_Duplicate_Review':product_dups,
 'Unmapped_Product_Records':[r for r in mapping if not r['Product_ID']],'Outside_Master_Records':outside,
 'Raw_Records':raw,'Transformation_Audit':audit,'Record_Lineage':lineage,'Rules':rules,'Data_Dictionary':dictionary}
for status,title in [('VERIFIED','Source_Verified'),('HISTORICAL','Historical'),('UNVERIFIED','Unverified'),('NOT_APPLICABLE','Not_Applicable'),('NOT_PUBLICLY_DISCLOSED','Not_Disclosed'),('CONFLICTING','Conflicting')]:
 tables[title]=[r for r in unique_claims if r['Value_State']==status]
for name,rows in tables.items():
 dump(CLEAN/(name+'.json'),rows)
 if not rows:continue
 keys=list(dict.fromkeys(k for r in rows for k in r))
 with (CLEAN/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:
  writer=csv.DictWriter(f,fieldnames=keys,lineterminator='\n');writer.writeheader()
  for r in rows:writer.writerow({k:enc(v) if isinstance(v,(list,dict)) else v for k,v in r.items()})
dump(CLEAN/'PRODUCT_ID_REGISTRY.json',registry)
dump(VER/'SOURCE_VERIFIED_RECORDS.json',tables['Source_Verified'])
dump(VER/'RESOLUTIONS.json',resolutions)
dump(OUT/'RECORD_COUNTS.json',{name:len(rows) for name,rows in tables.items()})
dump(OUT/'NORMALIZATION_METRICS.json',{'Mapping':mapmetrics,'Status_Counts_Unique':statuscounts,'Products':len(products),'All_Claims':len(claims),'Exact_Duplicate_Claims':len(dups),'New_Products':sum(p['Source_Phase']=='P6' for p in products),'Source_Conflicts':len(conflicts)})

# Excel uses literal strings only. Oversized original values are preserved in reconstructible chunks.
longs=[];wb=Workbook();wb.remove(wb.active)
def sheet(name,rows):
 ws=wb.create_sheet(name);keys=list(dict.fromkeys(k for r in rows for k in r)) if rows else ['Status']
 ws.append(keys)
 for r in rows:
  values=[]
  for k in keys:
   v=r.get(k)
   if isinstance(v,(list,dict,tuple)):v=enc(v)
   if isinstance(v,str) and len(v)>32000:
    lid=hid('LONG-',name,k,v)
    for i in range(0,len(v),28000):longs.append({'Long_Text_ID':lid,'Part':i//28000+1,'Text':v[i:i+28000]})
    v=lid
   values.append(v)
  ws.append(values)
 for row in ws:
  for c in row:
   if isinstance(c.value,str):c.data_type='s'
 for c in ws[1]:c.font=Font(bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='17365D')
 ws.freeze_panes='A2';ws.auto_filter.ref=ws.dimensions
 for col,k in enumerate(keys,1):ws.column_dimensions[ws.cell(1,col).column_letter].width=24 if k.endswith('_ID') else min(65,max(22,len(k)+4))
 return ws
for name,rows in tables.items():sheet(name,rows)
if longs:
 # Same oversized text may recur in audit views; keep unique parts once.
 longs=list({(r['Long_Text_ID'],r['Part']):r for r in longs}.values());sheet('Long_Text',longs)
dump(CLEAN/'Long_Text.json',longs)
xf=OUT/'PHASE_06_CLEANED_DATA.xlsx';wb.save(xf);wb.close()
with zipfile.ZipFile(xf) as z:assert z.testzip() is None
print(enc({'Workbook':str(xf),'Products':len(products),'Claims':len(claims),'Mapping':mapmetrics,'Exact_Duplicates':len(dups),'Conflicts':len(conflicts),'Raw_Rows':len(raw),'Long_Text_Parts':len(longs)}))



