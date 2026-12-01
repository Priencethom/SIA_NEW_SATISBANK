"""Finalize Phase 3 artifacts offline; preserve all original inputs and archived sources."""
import json,re,csv,hashlib,zipfile,ast
from pathlib import Path
from collections import Counter
import openpyxl
from openpyxl.styles import Font,PatternFill,Alignment
from bs4 import BeautifulSoup
import phase03_model as M
R=M.ROOT;C=M.CLEAN;P=M.OUT;RAW=M.RAW;VER=M.VER
products=M.load(C/'product_catalog.json');claims=M.load(C/'claim_evidence.json');terms=M.load(C/'product_terms_variants.json')
sources=M.load(C/'source_register.json');byid={r['Source_ID']:r for r in sources}
issues=M.load(C/'unresolved_issues.json');reg=M.load(C/'regulatory_evidence.json');dupes=M.load(C/'responsive_table_duplicates.json')
checks=[]
def check(name,ok,details):checks.append({'Check':name,'Status':'PASS' if ok else 'FAIL','Details':details})
# Explicit source metadata; never a copyright date or related-post date.
for s in sources:
 s['Publication Date']=None
 if s.get('HTTP_Status')==200 and s.get('File','').endswith('.html'):
  soup=BeautifulSoup((R/s['File']).read_bytes(),'html.parser')
  meta=soup.find('meta',attrs={'property':'article:published_time'})
  if meta and meta.get('content'):s['Publication Date']=meta['content'];s['Date Evidence']='HTML meta article:published_time; content-specific metadata'
for p in products:
 p['Publication Date']=byid[p['Source ID']].get('Publication Date')
 cat=p['Product Category'];deposit=cat in ['Savings','Checking','Time Deposit','Basic Deposit Account'];loan='Loan' in cat
 p['Record Kind']='Deposit' if deposit else 'Loan' if loan else 'Service'
 p['Currency']='Not Publicly Disclosed as one uniform denomination; see original amounts'
 p['Rate Interpretation']='Original rate basis, periodicity and conditions retained; no conversion, compounding or annualization inferred'
 if deposit and p['Loan Term Status']!='Not Applicable':
  p['Deposit Placement Term']=p['Loan Term'];p['Deposit Placement Term Status']=p['Loan Term Status']
  p['Loan Term']='Not Applicable — deposit placement terms are separate';p['Loan Term Status']='Not Applicable'
 for f in M.FIELDS:
  applicable=deposit if f in ['Minimum Opening Deposit','Maintaining Balance'] else loan if f in ['Loan Amount','Loan Term','Collateral Requirements'] else deposit or loan if f=='Interest Rate' else True
  if not applicable:p[f]='Not Applicable';p[f+' Status']='Not Applicable'
  elif f=='Interest Rate' and not p[f].startswith('Not Publicly Disclosed'):
   if not re.search(r'\d.*%|no interest|non.interest',p[f],re.I):p[f+' Status']='Numerical Rate Not Publicly Disclosed — qualitative source wording retained'
  elif f=='Loan Amount' and p[f].startswith('Not Publicly Disclosed'):p[f+' Status']='Not Publicly Disclosed — Requires Direct Bank Inquiry'
 if p['Review Flags']:p['Review Status']='Requires Direct Bank Inquiry / Source Reconciliation'
 else:p['Review Status']='Source-supported candidate; current terms and dates subject to confirmation'
# Claims retain exact source excerpts in addition to context-labelled extracted values.
content_cache={};html_cache={};table_cache={}
for s in sources:
 if s.get('Content_File'):
  content_cache[s['Source_ID']]={int(m[1]):m[2] for line in (R/s['Content_File']).read_text(encoding='utf-8').splitlines() if (m:=re.match(r'C(\d+): (.*)',line))}
def excerpt(c):
 sid=c['Source ID'];s=byid[sid];loc=c['Evidence Locator'];mapping=content_cache.get(sid,{})
 ml=re.search(r'page text L(\d+)',loc)
 if ml and s.get('Text_File'):
  rawlines=(R/s['Text_File']).read_text(encoding='utf-8').splitlines()
  found=next((line for line in rawlines if line.startswith('L'+ml[1]+':')),None)
  if found:return found,'EXACT_ORIGINAL_TEXT_LINE'
 ranges=list(re.finditer(r'C(\d+)(?:[–-]C?(\d+))?',loc))
 if ranges and mapping:
  selected=[]
  for m in ranges:
   a=int(m[1]);b=int(m[2] or a)
   selected.extend('C'+str(i)+': '+mapping[i] for i in range(a,b+1) if i in mapping)
  if selected:return '\n'.join(dict.fromkeys(selected)),'EXACT_CONTENT_LINES'
 mt=re.search(r'HTML table (\d+)(?:, row (\d+))?',loc)
 if mt:
  if sid not in table_cache:
   soup=BeautifulSoup((R/s['File']).read_bytes(),'html.parser')
   table_cache[sid]=[[[n.get_text(' ',strip=True) for n in row.find_all(['th','td'])] for row in t.find_all('tr')] for t in soup.find_all('table')]
  ti=int(mt[1])-1;tables=table_cache[sid]
  if ti<len(tables):
   data=tables[ti]
   if mt[2] and int(mt[2])<=len(data):data=[data[int(mt[2])-1]]
   return json.dumps(data,ensure_ascii=False),'EXACT_HTML_TABLE_CELLS'
 if 'JSON' in loc or 'JavaScript' in loc:
  f=RAW/(sid+('_loanData.json' if 'loanData' in loc else '_savingsData.json'))
  if f.exists():
   for key,item in M.load(f).items():
    if M.norm(item.get('title',''))==M.norm(c.get('Official Product Name') or ''):return json.dumps(item,ensure_ascii=False),'PUBLIC_EMBEDDED_PRODUCT_JSON'
 if sid=='PH2-CARRIED-BDA':
  r=next((x for x in reg if x['Bank ID']==c['Bank ID'] and x['Evidence Type']=='BSP NAMED BDA LIST'),None)
  if r:return json.dumps(r,ensure_ascii=False),'DATED_BSP_ROW_REFERENCE_WITH_ORIGINAL_ARCHIVE'
 if mapping:
  name=M.norm(c.get('Official Product Name') or '')
  selected=[(i,t) for i,t in mapping.items() if name and name in M.norm(t)]
  if selected:return '\n'.join('C'+str(i)+': '+t for i,t in selected[:4]),'SOURCE_NAME_OCCURRENCE_PLUS_DECLARED_LOCATOR'
  pairs=list(mapping.items())
  for idx in range(len(pairs)):
   window=pairs[idx:idx+4]
   if name and name in M.norm(' '.join(t for i,t in window)):
    return '\n'.join('C'+str(i)+': '+t for i,t in window),'EXACT_CONTIGUOUS_SOURCE_NAME_LINES'
 return 'See preserved original source and declared locator: '+loc,'DECLARED_SOURCE_LOCATOR_REQUIRES_MANUAL_CONTEXT_REVIEW'
for c in claims:
 c['Publication Date']=byid[c['Source ID']].get('Publication Date')
 c['Evidence Exact Excerpt'],c['Evidence Extraction']=excerpt(c)
 p=next((p for p in products if p['Unique Product ID']==c.get('Product ID')),None)
 if p and p['Record Kind']=='Deposit' and c['Field']=='Loan Term':c['Field']='Deposit Placement Term'
# Bank-wide regulatory records are intentionally not product offers.
bankreview=[];matrix=[]
required_categories=[('Savings accounts',['Savings']),('Basic deposit accounts',['Basic Deposit Account']),('Time deposits',['Time Deposit']),
('Personal loans',['Personal Loan']),('Salary loans',['Salary Loan']),('Agricultural loans',['Agricultural Loan']),('Business loans',['Business Loan']),
('Housing loans',['Housing Loan']),('Vehicle loans',['Vehicle Loan']),('Microfinance loans',['Microfinance Loan']),
('Remittance services',['Remittance']),('Digital banking services',['Digital Banking Service'])]
research_files={
'SB-001':'WEB_005_discovery.txt','SB-003':'WEB_005_discovery.txt','SB-005':'WEB_002_discovery.txt',
'SB-008':'WEB_002_discovery.txt','SB-010':'WEB_004_discovery.txt; WEB_007_identity.txt','SB-015':'WEB_001_initial.txt',
'SB-017':'WEB_001_initial.txt','SB-018':'WEB_001_initial.txt','SB-019':'WEB_002_discovery.txt',
'SB-024':'WEB_001_initial.txt','SB-028':'WEB_001_initial.txt','SB-032':'WEB_004_discovery.txt',
'SB-033':'WEB_003_discovery.txt; WEB_005_discovery.txt','SB-034':'WEB_002_discovery.txt',
'SB-035':'WEB_003_discovery.txt','SB-036':'WEB_004_discovery.txt','SB-037':'WEB_004_discovery.txt; WEB_006_discovery.txt',
'SB-038':'WEB_001_initial.txt','SB-039':'WEB_001_initial.txt','SB-040':'WEB_003_discovery.txt',
'SB-042':'WEB_003_discovery.txt; WEB_006_discovery.txt; WEB_007_identity.txt'}
for bid in M.scope:
 ps=[p for p in products if p['Bank ID']==bid];bs=[s for s in sources if s['Bank_ID']==bid and s.get('HTTP_Status')==200]
 website=next((s['Requested_URL'] for s in bs if s.get('Content_File')),None)
 old=[p for p in M.existing if p['Bank ID']==bid]
 b={'Bank ID':bid,'Canonical Bank':M.banks[bid]['Official Bank Name'],'Canonical Type':M.banks[bid]['Bank Type'],
 'Scope':'Supplemental user-named thrift' if bid=='SB-028' else 'Core rural/cooperative','Existing Catalog Records':len(old),'Priority':'P0 — no existing catalog records',
 'Investigation Status':'Reviewed official pages, regulatory evidence and discovery leads','Research Transcript Files':research_files[bid],
 'Reviewed Bank Website':website or 'Not Verified — no authenticated product website established',
 'New Source-Supported Catalog Records':len(ps),'Product Currentness':'Official source wording / dated regulator entries; no blanket current-offer certification',
 'Remaining Action':'Requires Direct Bank Inquiry for undisclosed terms, identity/site gaps and all held exceptions'}
 bankreview.append(b)
 for label,cats in required_categories:
  pp=[p for p in ps if p['Product Category'] in cats]
  status='Official source evidence — see dates and review flags' if pp else 'Not Verified — Requires Direct Bank Inquiry'
  matrix.append({'Bank ID':bid,'Requirement':label,'Status':status,'Product IDs':'; '.join(p['Unique Product ID'] for p in pp),
  'Evidence Basis':'Named bank products/services or dated BSP BDA list only; no classification inference','Action':'Reconfirm current offer and branch/channel applicability' if pp else 'No qualifying named offer in reviewed sources; do not infer No'})
 for f in M.FIELDS[:9]:
  pp=[p for p in ps if p[f+' Status'] not in ['Not Applicable','Not Publicly Disclosed'] and not p[f].startswith('Not Publicly Disclosed')]
  matrix.append({'Bank ID':bid,'Requirement':f,'Status':'Published source values — see product/variant scope' if pp else 'Not Publicly Disclosed in reviewed sources — Requires Direct Bank Inquiry' if ps else 'Not Verified — Requires Direct Bank Inquiry',
  'Product IDs':'; '.join(p['Unique Product ID'] for p in pp),'Evidence Basis':'Product-level source evidence; fields retain original qualifiers','Action':'Resolve undisclosed numeric terms, fees and effective dates'})
fieldmetrics=[]
for field in M.FIELDS:
 applicable=[p for p in products if p[field+' Status']!='Not Applicable']
 present=[p for p in applicable if not p[field].startswith('Not Publicly Disclosed')]
 fieldmetrics.append({'Field':field,'Applicable Products':len(applicable),'Source Wording Present':len(present),'Presence Rate':len(present)/len(applicable) if applicable else None,
 'Definition':'Content presence, not verified current completeness. Qualitative rates count as text; numerical rate disclosure is separately reported.'})
site_counts=Counter(s.get('HTTP_Status') for s in sources)
integrity=[]
for rel,v in M.load(P/'INPUT_BASELINE.json').items():
 f=R/rel;ok=M.sha(f)==v['sha256'] and f.stat().st_size==v['bytes']
 integrity.append({'File':rel,'Before SHA256':v['sha256'],'After SHA256':M.sha(f),'Status':'UNCHANGED' if ok else 'CHANGED'})
 check('Protected input unchanged: '+rel,ok,'Original source/audit inputs retain exact bytes')
check('All core banks reviewed',len([b for b in bankreview if b['Scope']=='Core rural/cooperative'])==20,'18 rural + 2 cooperative; Producers remains supplemental thrift')
check('Every bank initially without catalog',all(b['Existing Catalog Records']==0 for b in bankreview),'Priority established from original workbook, not assumed')
check('Unique product IDs',len({p['Unique Product ID'] for p in products})==len(products),'One PRD ID per canonical bank/name key')
check('No collision with original IDs',not({p['Unique Product ID'] for p in products}&M.existing_ids),'Existing PRD-0001 through PRD-0047 untouched')
check('Stable ID registry',all(M.load(C/'PRODUCT_ID_REGISTRY.json')[p['Registry Key']]==p['Unique Product ID'] for p in products),'Reruns preserve allocated IDs')
check('All product bank IDs canonical and in scope',all(p['Bank ID'] in M.scope for p in products),'No new bank identities or classification inferred')
check('Unique canonical bank/name products',len({p['Registry Key'] for p in products})==len(products),'Exact repeats do not create products')
check('Every claim has provenance',all(c['Source URL'] and c['Source File'] and c['Source SHA256'] and c['Evidence Locator'] and c['Evidence Exact Excerpt'] for c in claims),'URL, preserved bytes, digest, date, locator and exact excerpt/context')
check('Claim product links valid',all(not c['Product ID'] or c['Product ID'] in {p['Unique Product ID'] for p in products} for c in claims),'No orphan product evidence')
check('All claim source hashes match',all(M.sha(R/c['Source File'])==c['Source SHA256'] for c in claims),'Evidence resolves to immutable downloaded source bytes')
check('All archived sources match manifest',all(not s.get('File') or M.sha(R/s['File'])==s['SHA256'] for s in sources),'No valid downloaded data overwritten')
check('Unavailable statuses retained',all(p[f] for p in products for f in M.FIELDS),'Explicit Not Publicly Disclosed / Not Applicable, no invented null-as-zero')
check('No product for directory-only five banks',not any(p['Bank ID'] in ['SB-001','SB-003','SB-032','SB-037','SB-042'] for p in products),'Identity/regulatory listing alone does not generate a product')
check('Producers remains thrift',all(p['Bank Category']=='Thrift Bank' for p in products if p['Bank ID']=='SB-028'),'User-named institution not reclassified rural')
check('ICCB crop percentages not interest',all(p['Interest Rate'].startswith('Not Publicly Disclosed') for p in products if p['Bank ID']=='SB-019' and p['Official Product Name']=='Crop Production Loan'),'Unlabeled/placeholder crop graphics not zero-rate financial facts')
check('BDA and transfer exceptions held',all(p['Review Flags'] for p in products if (p['Bank ID']=='SB-039' and p['Official Product Name']=='Basic Deposit Account') or (p['Bank ID']=='SB-028' and p['Official Product Name'] in ['Basic Deposit Account','InstaPay'])),'No silent conflict reconciliation')
check('No loan terms mislabeled on deposits',all(p['Loan Term Status']=='Not Applicable' for p in products if p['Record Kind']=='Deposit'),'Deposit placement periods kept separately')
check('Full bank requirement matrix',len(matrix)==len(M.scope)*21,'21 banks x 21 requested categories/fields = 441 rows')
expected_openings={'Regular Savings Account':'P1,500.00','Basic Deposit Account':'P100.00','Premium Savings Deposit':'P25,000.00','Diamond Savings Account':'P50,000.00','Youngster Savers Club':'P100.00','Super Savings Deposit':'P50,000.00','Demand Deposit':'P25,000.00','Certificate Time Deposit':'P20,000.00'}
check('Mangaldan opening amount semantics',all(next(p for p in products if p['Bank ID']=='SB-039' and p['Official Product Name']==name)['Minimum Opening Deposit'].startswith('Initial Deposit') and amount in next(p for p in products if p['Bank ID']=='SB-039' and p['Official Product Name']==name)['Minimum Opening Deposit'] for name,amount in expected_openings.items()),'Eight source-labelled money fields; no ID/document text mistaken for amounts')
check('Mangaldan salary documents',any(p['Bank ID']=='SB-039' and p['Official Product Name']=='Salary Loan' and 'Certificate of Employment' in p['Documentary Requirements'] and 'MOA from Employer' in p['Documentary Requirements'] for p in products),'Actual borrower checklist retained')
check('No invented Mangaldan car checklist',all(p['Documentary Requirements'].startswith('Not Publicly Disclosed') for p in products if p['Bank ID']=='SB-039' and p['Official Product Name']=='Car Loan'),'Borrower/Comaker empty headings are not a document list')
check('Newsletter excluded from banking products',not any(p['Official Product Name']=='FICOnnect' for p in products),'Newsletter archive is not a digital banking application; old reserved ID never reused')
check('FCDU opening amount not ADB or rate',any(p['Bank ID']=='SB-028' and p['Official Product Name']=='FCDU Savings Deposit' and p['Minimum Opening Deposit']=='US$100.00' for p in products),'Opening US$100 distinct from US$200 interest-earning threshold and 0.05% rate')
for s in sources:
 if s.get('Status')=='HTTP_ERROR':
  issues.append({'Issue ID':'ACCESS-'+s['Source_ID'],'Bank ID':s['Bank_ID'],'Issue':f"HTTP {s.get('HTTP_Status')} at "+s['Requested_URL'],'Disposition':'Error body archived separately; no product facts extracted from error responses; some failures are irrelevant malformed navigation links'})
issues.extend([
{'Issue ID':'UNVERIFIED-WIX','Bank ID':'SB-035','Issue':'A Wix page attributed to Rural Bank of Balungao was found without qualifying official ownership corroboration.','Disposition':'Excluded its rates/product terms; retain BSP listed BDA only; direct bank inquiry'},
{'Issue ID':'WRONG-SUMMIT-URL','Bank ID':'SB-042','Issue':'Third-party remittance listing points to JG Summit group website.','Disposition':'Rejected identity association; Summit (Tublay) is not automatically linked to the conglomerate'},
{'Issue ID':'UNDATED-SOURCES','Bank ID':'ALL','Issue':'Most bank product pages lack an effective date and may contain qualitative or outdated disclosures.','Disposition':'Source observation is not a present-day fee guarantee. No numeric rate invented from competitive/higher wording.'}])
# Preserve a stable issue register when final readback is rerun.
issues=list({r['Issue ID']:r for r in issues}.values())
# Conservative source-evidence subset, not a released final dataset.
supported=[p for p in products if not p['Review Flags'] and p['Product Status']=='OFFICIAL_SOURCE_OBSERVED_CURRENT_TERMS_NOT_INDEPENDENTLY_CONFIRMED']
M.dump(VER/'SOURCE_SUPPORTED_CANDIDATES.json',supported);M.csvout(VER/'SOURCE_SUPPORTED_CANDIDATES.csv',supported)
(VER/'READ_ME.md').write_text('# Source-supported research candidates\n\nOfficial source wording only, with original dates, bank scope and claim references. This is not final/released/current product certification. All flagged, navigation-only and regulator-only candidates remain in cleaned data for review. No database import, final dataset overwrite, account access or schema change was performed.\n',encoding='utf-8')
for name,data in [('product_catalog',products),('claim_evidence',claims),('product_terms_variants',terms),('regulatory_evidence',reg),
('bank_investigation_21',bankreview),('requirements_matrix_441',matrix),('unresolved_issues',issues),('field_completeness',fieldmetrics)]:
 M.dump(C/(name+'.json'),data);M.csvout(C/(name+'.csv'),data)
sourceview=[{k:v for k,v in s.items() if k!='Links'}|{'Link Count':len(s.get('Links',[]))} for s in sources]
M.dump(C/'source_register.json',sources)
readme=[{'Topic':k,'Definition':v} for k,v in [
('Scope','20 canonical rural/cooperative banks plus user-named Producers as supplemental thrift. All originally have zero Product Catalog records.'),
('Source standard','Bank-owned/public product pages and BSP/PDIC evidence. RBAP is an industry identity/discovery directory, not a regulator or product tariff.'),
('IDs','Stable research PRD IDs continue after existing PRD-0047, allocated once in PRODUCT_ID_REGISTRY.json. Existing workbook and live DB not edited.'),
('Evidence','Claim-level URL, original-file hash, date, content/table/JSON/PDF locator and exact excerpt. Exact source wording and analyst context are distinguished.'),
('Status','Not Publicly Disclosed means absent in reviewed accessible source; Not Verified means qualifying evidence/site unavailable; direct bank inquiry resolves gaps.'),
('Currentness','Official source observed is not blanket current offer or current price confirmation. Publication metadata is distinct from effective dates and access dates.'),
('Regulatory','Demand authorization/listing does not establish a named checking product. BDA lists preserve Q2 2026 scope; general BSP category caps do not become bank-specific tariffs.'),
('Products','Catalog contains named products, source-listed service names and explicit families/variants. Granularity/flags stay visible; no duplicate IDs from responsive HTML repeats.'),
('Values','Caps/ranges, ADB versus maintaining balance, client types, periodicity, add-on versus diminishing versus EIR and currencies stay in original wording. No unsupported annualization.'),
('Safety','Original application files/datasets and database untouched. Every write remains under new Phase_03_Rural_Cooperative stage folders. No import or final release.'),
('Checkpoint','Nine reviewed files: WEB_001 to WEB_007 research transcripts and archive_sources.py / phase03_model.py. Downloads reused; incomplete model corrected and curation/report steps added.'),
('Caveat','Some source locators require manual context review, explicitly labeled in Evidence Extraction; archived originals remain definitive.')]]
sheets={'Read_Me':readme,'Bank_Investigation_21':bankreview,'Product_Catalog':products,'Claim_Evidence':claims,'Product_Term_Variants':terms,
'Loan_Product_Details':[p for p in products if p['Record Kind']=='Loan'],'Deposit_Details':[p for p in products if p['Record Kind']=='Deposit'],
'Remittance_Digital_Services':[p for p in products if p['Record Kind']=='Service'],'Requirements_Matrix_441':matrix,'Regulatory_Evidence':reg,
'Source_Register':sourceview,'Field_Completeness':fieldmetrics,'Unresolved_Issues':issues,'Responsive_Duplicates':dupes,
'ID_Registry':[{'Registry Key':k,'Product ID':v,'Catalog Status':'ACTIVE_RESEARCH_RECORD' if v in {p['Unique Product ID'] for p in products} else 'RESERVED_EXCLUDED_NEVER_REUSE'} for k,v in M.load(C/'PRODUCT_ID_REGISTRY.json').items()],
'Nine_File_Checkpoint_Review':M.load(P/'NINE_FILE_CHECKPOINT_REVIEW.json'),'Integrity':integrity,'Validation_Checks':checks}
def workbook():
 w=openpyxl.Workbook();w.remove(w.active)
 for name,data in sheets.items():
  s=w.create_sheet(name);keys=list(dict.fromkeys(k for r in data for k in r));s.append(keys)
  for r in data:
   rn=s.max_row+1
   for i,k in enumerate(keys,1):
    v=r.get(k)
    if isinstance(v,(dict,list)):v=json.dumps(v,ensure_ascii=False)
    if isinstance(v,str) and len(v)>32767:raise ValueError('Excel text overflow: '+name+' '+k)
    c=s.cell(rn,i,v)
    if isinstance(v,str):c.data_type='s'
    c.alignment=Alignment(vertical='top',wrap_text=True)
    if k=='Presence Rate' and isinstance(v,(float,int)):c.number_format='0.00%'
   s.row_dimensions[rn].height=45
  for c in s[1]:c.font=Font(bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='1652A3')
  for i,k in enumerate(keys,1):s.column_dimensions[openpyxl.utils.get_column_letter(i)].width=min(65,max(16,len(k)+2))
  s.freeze_panes='A2';s.auto_filter.ref=s.dimensions;s.sheet_view.zoomScale=80
 w.save(P/'PHASE_03_RURAL_COOPERATIVE_BANKS.xlsx');return w
w=workbook()
with zipfile.ZipFile(P/'PHASE_03_RURAL_COOPERATIVE_BANKS.xlsx') as z:check('XLSX CRC',z.testzip() is None,'Saved workbook archive valid')
rw=openpyxl.load_workbook(P/'PHASE_03_RURAL_COOPERATIVE_BANKS.xlsx',read_only=True,data_only=False)
check('Workbook data rows reconcile',all(rw[n].max_row==len(d)+1 for n,d in sheets.items() if n!='Validation_Checks'),'Every sheet data row preserved')
check('No spreadsheet formulas',not any(c.data_type=='f' for s in rw for row in s for c in row),'Source strings stored literally, no formula injection')
rw.close();w=workbook()
M.dump(P/'VALIDATION_RESULTS.json',checks);M.csvout(P/'VALIDATION_RESULTS.csv',checks);M.dump(P/'INTEGRITY_RESULTS.json',integrity)
summary={'products':len(products),'claims':len(claims),'variant_rows':len(terms),'regulatory_rows':len(reg),
'core_banks':20,'supplemental_thrift_banks':1,'core_banks_with_named_products':len({p['Bank ID'] for p in products if p['Bank ID']!='SB-028'}),
'product_ids':[min(p['Unique Product ID'] for p in products),max(p['Unique Product ID'] for p in products)],
'source_attempts':len(sources)-3,'successful_downloads':sum(s.get('HTTP_Status')==200 and not s['Source_ID'].startswith('PH2') for s in sources),
'carried_phase2_sources':3,'source_supported_unflagged_candidates':len(supported),
'passes':sum(c['Status']=='PASS' for c in checks),'failures':sum(c['Status']=='FAIL' for c in checks),
'sheets':len(w.sheetnames),'by_bank':dict(Counter(p['Bank ID'] for p in products)),'evidence_methods':dict(Counter(c['Evidence Extraction'] for c in claims))}
M.dump(P/'RUN_SUMMARY.json',summary);print(json.dumps(summary,indent=2))
if summary['failures']:raise SystemExit('Phase 3 validation failed')
