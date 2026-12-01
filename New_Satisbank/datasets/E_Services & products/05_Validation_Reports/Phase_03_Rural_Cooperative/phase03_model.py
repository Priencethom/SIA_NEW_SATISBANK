"""Offline Phase 3 evidence model. Does not import the SatisBank app or access a DB."""
import csv,hashlib,json,re,unicodedata
from collections import defaultdict
from pathlib import Path
import openpyxl
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[3]
TAG='Phase_03_Rural_Cooperative'
SRC=ROOT/'datasets/01_Official_Sources'/TAG;RAW=ROOT/'datasets/02_Raw_Extracted_Data'/TAG
CLEAN=ROOT/'datasets/03_Cleaned_Data'/TAG;VER=ROOT/'datasets/04_Verified_Data'/TAG;OUT=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def compact(s):return re.sub(r'\s+',' ',str(s or '')).strip()
def norm(s):return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s).casefold())
def sheetrows(w,s):
 d=list(w[s].values);return [dict(zip(d[0],r)) for r in d[1:] if r[0]]
master=sheetrows(openpyxl.load_workbook(ROOT/'datasets/06_Backup/Phase_01_Audit/B_Bank master & scope_REFERENCE_BACKUP.xlsx',read_only=True,data_only=True),'Bank Master')
banks={r['Bank ID']:r for r in master}
scope=[r['Bank ID'] for r in master if r['Bank Type'] in ['Rural Bank','Cooperative Bank']]
assert len(scope)==20
scope.append('SB-028')
existing=sheetrows(openpyxl.load_workbook(ROOT/'datasets/E_Services & products.xlsx',read_only=True,data_only=True),'Product Catalog')
existing_ids={r['Unique Product ID'] for r in existing}
sources=load(SRC/'SOURCE_MANIFEST.json')
byid={r['Source_ID']:r for r in sources}
def source(value):
 if value in byid:return byid[value]
 return next(r for r in sources if r['Requested_URL']==value)
def lines(value):
 r=source(value);p=ROOT/r['Content_File']
 return [(int(m[1]),m[2]) for line in p.read_text(encoding='utf-8').splitlines() if (m:=re.match(r'C(\d+): (.*)',line))]
def block(value,a=1,b=100000):
 return '\n'.join(t for i,t in lines(value) if a<=i<=b)
def html(value):return BeautifulSoup((ROOT/source(value)['File']).read_bytes(),'html.parser')
products=[];claims=[];terms=[];issues=[];regulatory=[];duplicates=[]
registryfile=CLEAN/'PRODUCT_ID_REGISTRY.json'
registry=load(registryfile) if registryfile.exists() else {}
next_id=max([int(x.split('-')[1]) for x in existing_ids]+[int(v.split('-')[1]) for v in registry.values()])+1
FIELDS=['Minimum Opening Deposit','Maintaining Balance','Interest Rate','Loan Amount','Loan Term','Eligibility Requirements','Documentary Requirements','Transaction Fees','Processing Fees','Collateral Requirements']
def product(bid,name,category,src,details=None,locator=None,flags=None,name_basis=None):
 global next_id
 r=source(src);key=bid+'|'+norm(name)
 found=next((p for p in products if p['Registry Key']==key),None)
 if found:return found
 if key not in registry:registry[key]=f'PRD-{next_id:04d}';next_id+=1
 p={'Unique Product ID':registry[key],'Bank ID':bid,'Bank Name':banks[bid]['Official Bank Name'],'Bank Category':banks[bid]['Bank Type'],
 'Scope':'USER_NAMED_SUPPLEMENTAL_THRIFT' if bid=='SB-028' else 'CANONICAL_RURAL_COOPERATIVE',
 'Product Category':category,'Official Product Name':name,'Product Name Basis':name_basis or 'Exact official source heading/body/anchor; capitalization preserved',
 'Official Product URL':r['Requested_URL'],'Source ID':r['Source_ID'],'Publication Date':None,'Effective Date':None,
 'Last Verification Date':'2026-11-29','Product Status':'OFFICIAL_SOURCE_OBSERVED_CURRENT_TERMS_NOT_INDEPENDENTLY_CONFIRMED',
 'Release Status':'RESEARCH_ONLY_NOT_IMPORTED','Review Flags':'; '.join(flags or []),'Registry Key':key,
 'Pangasinan Availability':'Requires Direct Bank Inquiry — site/product evidence does not establish branch-specific availability'}
 for f in FIELDS:p[f]='Not Publicly Disclosed in reviewed sources';p[f+' Status']='Not Publicly Disclosed'
 products.append(p)
 claim(p,'Official Product Name',name,src,locator or 'HTML heading or linked product label',status='OFFICIAL_SOURCE_NAME')
 if details:claim(p,'Published Product Details',details,src,locator or 'Official product content',status='OFFICIAL_PUBLISHED_WORDING')
 return p
def claim(p,field,value,src,locator,status='OFFICIAL_PUBLISHED_WORDING',effective=None):
 if value is None or compact(value)=='':return
 r=source(src);cid=f'CLM-{len(claims)+1:06d}'
 item={'Claim ID':cid,'Product ID':p['Unique Product ID'] if p else None,'Bank ID':p['Bank ID'] if p else r.get('Bank_ID'),
 'Official Product Name':p['Official Product Name'] if p else None,'Field':field,'Value Original':value,
 'Source ID':r['Source_ID'],'Source URL':r['Requested_URL'],'Source File':r.get('File'),'Source SHA256':r.get('SHA256'),
 'Evidence Locator':locator,'Access Date':r.get('Access_Date','2026-11-29'),'Access Timezone':'Asia/Taipei','Publication Date':None,'Effective Date':effective,
 'Verification':status,'Currentness':'Source observed; current applicability requires bank confirmation unless dated terms explicitly stated'}
 claims.append(item)
 if p and field in FIELDS:
  if p[field].startswith('Not Publicly Disclosed'):p[field]=value
  elif value not in p[field]:p[field]+='\n[ADDITIONAL SOURCE/VARIANT]\n'+value
  p[field+' Status']='Officially Published — See Conditions'
 return cid
def setfield(p,f,src,a,b=None,status='OFFICIAL_PUBLISHED_WORDING',effective=None):
 v=block(src,a,b or a);return claim(p,f,v,src,f'content lines C{a}–C{b or a}',status,effective)
def classify(p,src,a,b):
 ls=[(i,t) for i,t in lines(src) if a<=i<=b]
 pats={
 'Minimum Opening Deposit':r'(?:initial deposit|opening amount|to open an account|minimum (?:placement|deposit))',
 'Maintaining Balance':r'maintaining balance|no maintaining',
 'Interest Rate':r'interest rate|interest.*(?:per annum|per month)|(?:\d[\d.,]*\s*%).*(?:p\.?a|annum|month|diminishing)|no interest',
 'Loan Amount':r'loan amount|loanable amount|credit line is|max(?:imum)? financing',
 'Loan Term':r'loan term|term of (?:loan|the credit line)|term.*drawdown|paid for a term|year credit line|placement term|term of placement',
 'Eligibility Requirements':r'can be accessed|eligible|citizen|resident|years old|at least.*years.*(?:work|operation)|qualified|permanent.*employ',
 'Documentary Requirements':r'application form|valid.*id|id.*picture|proof of|permit|tax return|payslip|certificate|tax declaration|income tax|TCT|CCT|bank statement|BARC|MARO|deed|affidavit|picture|co-maker|clearance',
 'Transaction Fees':r'fee|dormancy|pre-termination|penalt|charge',
 'Processing Fees':r'processing fee|service charge|service fee|appraisal fee|lending commission',
 'Collateral Requirements':r'secured by|collateral|mortgage|assignment of|post.dated checks|warehouse stock receipt'}
 for f,pat in pats.items():
  bare={'interestrate','initialdeposit','maintainingbalance','minimumrequiredopeningamount','loanamount','loanterm','eligibilitycriteria','requirements','documentaryrequirements','loanrates'}
  selected=[(i,t) for i,t in ls if re.search(pat,t,re.I) and norm(t) not in bare]
  if selected:claim(p,f,'\n'.join(t for i,t in selected),src,'; '.join('C'+str(i) for i,t in selected))
def segment(src,start,end,a=1):
 ls=lines(src);i=next(i for i,t in ls if i>=a and t==start)
 j=next((k for k,t in ls if k>i and t==end),ls[-1][0]+1)
 return i,j-1
def table_data(src):
 soup=html(src)
 return [(i,t,[[c.get_text(' ',strip=True) for c in row.find_all(['th','td'])] for row in t.find_all('tr')]) for i,t in enumerate(soup.find_all('table'),1)]
def tableclaims(p,src,ti,rows,variant=None):
 for ri,row in enumerate(rows,1):
  terms.append({'Product ID':p['Unique Product ID'] if p else None,'Bank ID':p['Bank ID'] if p else source(src)['Bank_ID'],'Source ID':source(src)['Source_ID'],
  'Source URL':source(src)['Requested_URL'],'Table':ti,'Row':ri,'Variant':variant,'Cells Original':json.dumps(row,ensure_ascii=False),
  'Scope':'Source table, not flattened bank-wide tariff; preserve column headers, ranges and basis'})
  claim(p,'Published Table Row',json.dumps(row,ensure_ascii=False),src,f'HTML table {ti}, row {ri}'+(' / '+variant if variant else ''))
def kvtable(p,src,ti,rows):
 tableclaims(p,src,ti,rows)
 mapping={'Minimum Initial Deposit':'Minimum Opening Deposit','Initial Deposit':'Minimum Opening Deposit','Minimum Initial Placement':'Minimum Opening Deposit',
 'Minimum Placement Amount':'Minimum Opening Deposit','Maintaining Balance':'Maintaining Balance','Interest Rate':'Interest Rate','Amount':'Loan Amount',
 'Placement Term':'Loan Term','Term/Repricing Cycle':'Loan Term','Service Charge':'Processing Fees','Collateral':'Collateral Requirements','Purpose':'Product Purpose'}
 for ri,row in enumerate(rows,1):
  if len(row)<2:continue
  f=mapping.get(row[0])
  if not f and re.search('charge|fee|penalt|stamp|DST',row[0],re.I):f='Transaction Fees'
  if row[0]=='Payment Scale' and re.search('year|month.*term',row[1],re.I):f='Loan Term'
  if f:claim(p,f,row[0]+': '+row[1],src,f'HTML table {ti}, row {ri}')
def issue(code,bid,detail,disposition,src=None):
 issues.append({'Issue ID':code,'Bank ID':bid,'Issue':detail,'Disposition':disposition,'Source ID':source(src)['Source_ID'] if src else None})
def csvout(p,data):
 if not data:p.write_text('',encoding='utf-8');return
 keys=list(dict.fromkeys(k for r in data for k in r))
 with p.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=keys);w.writeheader()
  for r in data:
   w.writerow({k:("'"+v if isinstance(v,str) and v.startswith(('=','+','-','@')) else v) for k,v in r.items()})
