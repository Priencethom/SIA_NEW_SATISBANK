"""Offline Phase 2 research extraction. No application imports, database connections or release."""
import csv, difflib, hashlib, json, re, unicodedata, zipfile
from collections import Counter,defaultdict
from pathlib import Path
import openpyxl
from openpyxl.styles import Font,PatternFill,Alignment
ROOT=Path(__file__).resolve().parents[3]
SRC=ROOT/'datasets/01_Official_Sources/Phase_02_BSP'
RAW=ROOT/'datasets/02_Raw_Extracted_Data/Phase_02_BSP'
CLEAN=ROOT/'datasets/03_Cleaned_Data/Phase_02_BSP'
VER=ROOT/'datasets/04_Verified_Data/Phase_02_BSP'
OUT=Path(__file__).resolve().parent
DATE='2026-11-28'
URL={
'BDA':'https://www.bsp.gov.ph/Lists/Directories/Attachments/18/BDA.pdf',
'DEMAND':'https://www.bsp.gov.ph/Lists/Directories/Attachments/6/demand.pdf',
'TRANSFER':'https://www.bsp.gov.ph/PaymentAndSettlement/Fees.pdf',
'CARD':'https://www.bsp.gov.ph/Pages/InclusiveFinance/TableOfFeesAndCharges.aspx'}
ASOF={'BDA':'Q2 2026','DEMAND':'2026-06-30','TRANSFER':'2026-10-31','CARD':None}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def compact(s):return re.sub(r'\s+',' ',str(s or '')).strip()
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
def getrows(w,s):
 d=list(w[s].values);return [dict(zip(d[0],r)) for r in d[1:] if any(x is not None for x in r)]
def writecsv(p,data):
 if not data:p.write_text('',encoding='utf-8');return
 keys=list(dict.fromkeys(k for r in data for k in r))
 with p.open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=keys);w.writeheader()
  for r in data:w.writerow({k:("'"+v if isinstance(v,str) and v.startswith(('=','+','-','@')) else v) for k,v in r.items()})
def norm(v):
 v=unicodedata.normalize('NFKD',v).casefold().replace('&',' and ')
 for a,b in [('rb','rural bank'),('corp','corporation'),('incorporated','inc')]:v=re.sub(r'\b'+a+r'\b',b,v)
 return re.sub('[^a-z0-9]','',v)
master=getrows(openpyxl.load_workbook(ROOT/'datasets/06_Backup/Phase_01_Audit/B_Bank master & scope_REFERENCE_BACKUP.xlsx',read_only=True,data_only=True),'Bank Master')
banks={r['Bank ID']:r for r in master};aliases=defaultdict(set);aliasrows=[]
def addalias(name,bid,basis):
 aliases[norm(name)].add(bid);aliasrows.append(dict(Source_Name=name,Bank_ID=bid,Basis=basis))
for b in master:
 for k in ['Official Bank Name','Registered/Legal Bank Name']:addalias(b[k],b['Bank ID'],'Canonical '+k+'; punctuation/case only')
special={
'005':['Bayanihan Bank, Inc.'],'006':['BDO Network Bank, Inc.'],'008':['BHF Rural Bank Inc'],
'009':['Bank of the Philippine Islands1/','BPI'],'010':['Camiling RB Inc'],'012':['CHINABANK'],
'015':['CSFirst Bank, Inc. -A Rural Bank'],'017':['First Isabela Cooperative Bank (FICOBANK)'],
'019':['Ilocos Consolidated Cooperative Bank'],'021':['Malayan Savings Bank, Inc.'],
'023':['Metropolitan Bank and Trust Company','METROBANK'],'025':['Philippine Business Bank, Inc., A Savings Bank'],
'026':['PNB ABC'],'030':['Queen City Development Bank, Inc. or Queenbank, A Thrift Bank'],
'031':['Rizal Commercial Banking Corp (RCBC Group)','RCBC BANKARD'],'033':['RB of Anda (Pangasinan) Inc'],
'035':['RB of Balungao (Pangasinan) Inc'],'036':['RB of Bayambang (Pangasinan) Inc'],
'038':['RB of Central Pangasinan (Bayambang) Inc'],'039':['RB of Mangaldan Inc (Bangko Rural Ng Mangaldan Ink)'],
'042':['Summit Bank (Rural Bank of Tublay, Inc.)'],'046':['Overseas Filipino Bank, Inc.'],'048':['UnionDigital Bank, Inc.'],
'007':['BANCO DE ORO'],'002':['ASIA UNITED BANK'],'016':['EWB'],'020':['LBP'],'022':['MPI'],
'041':['SECURITY BANK'],'043':['UNION BANK']}
for num,names in special.items():
 for name in names:
  basis='Curated lexical variant of canonical name; no fuzzy acceptance'
  if num=='021':basis='Canonical Official Website https://www.malayanbank.com/ identifies Malayan Savings Bank; supplemental evidence archived; legal-name discrepancy retained, master unchanged'
  if name in ['PNB ABC','EWB','LBP','MPI','RCBC BANKARD','BANCO DE ORO']:basis='Contextual issuer association from aligned BSP Card Product/s and canonical names; bank-level only, not exact legal issuer/successor or current fee certification'
  addalias(name,'SB-'+num,basis)
matches=[];unmatched={};evidence=[]
def common(source,page,ref,name):
 ids=aliases.get(norm(name),set());bid=next(iter(ids)) if len(ids)==1 else None
 ms='MATCHED_DOCUMENTED_NAME' if bid else 'UNMATCHED_OR_AMBIGUOUS'
 matches.append(dict(Source=source,Name=name,Reference=ref,Bank_ID=bid,Status=ms))
 if not bid and (source,name) not in unmatched:
  near=difflib.get_close_matches(norm(name),aliases,n=3,cutoff=.72)
  unmatched[source,name]=dict(Source=source,Name=name,Reference=ref,Status=ms,Candidate_IDs_REVIEW_ONLY=';'.join(sorted({i for a in near for i in aliases[a]})),Reason='Outside canonical scope or unresolved identity; fuzzy proposals not accepted; no parent/successor inference')
 p=SRC/('BSP_'+source+'.pdf') if source!='CARD' else RAW/'BSP_CARD_web_extracted.txt'
 r=dict(Evidence_ID=ref,Source=source,Source_Bank=name,Bank_ID=bid,Match_Status=ms,Source_URL=URL[source],Page=page,
 Document_As_Of=ASOF[source],As_Of_Precision='QUARTER' if source=='BDA' else 'DAY' if ASOF[source] else 'NOT_PUBLISHED',
 Publication_Date=None,Effective_Date=None,Access_Date=DATE,Access_Timezone='Asia/Taipei',
 Source_Compilation_Date='2026-11-12' if source=='TRANSFER' else None,Source_File=str(p.relative_to(ROOT)),Source_SHA256=sha(p),
 Verification='UNDATED_REFERENCE_CURRENTNESS_UNVERIFIED' if source=='CARD' else 'BSP_PUBLISHED_AS_OF_DATE',
 Release_Status='RESEARCH_STAGING_ONLY_NOT_IMPORTED')
 evidence.append(dict(r));return r
pages={t:json.loads((RAW/('BSP_'+t+'_pages.json')).read_text(encoding='utf-8')) for t in ['BDA','DEMAND','TRANSFER']}
bda=[];br=[]
for p in pages['BDA']:
 for ti,table in enumerate(p['tables'],1):
  for ri,row in enumerate(table,1):
   if not row[0] or not row[0].isdigit():continue
   n=int(row[0]);r=common('BDA',p['page'],f'BDA-P{p["page"]}-N{n}',compact(row[1]))
   r.update(Source_Number=n,Table=ti,Table_Row=ri,Product_Name=compact(row[2]),Product_Name_Original=row[2],
   Contact=row[3],Email=row[4],Product_Source_Links=row[5],Availability='BSP_LISTED_AS_OF_Q2_2026',
   Product_ID=None,Product_Mapping='SOURCE_NAME_BUNDLE_NOT_LINKED_TO_EXISTING_PRODUCT_ID',Initial_Deposit_Exact=None,
   Product_Specific_Maintaining_Balance=None,Exception=None)
   if n==2:r['Exception']='BPI row has legacy Robinsons link/contact; current named product needs confirmation; explicit merger footnote retained'
   if n==82:r['Exception']='SOURCE_COLUMN_OVERFLOW: bank name ends Isa; product cell starts bela); unresolved source row retained'
   bda.append(r);br.append(dict(Page=p['page'],Table=ti,Row=ri,Cells=json.dumps(row,ensure_ascii=False)))
demand=[];dr=[];section=None
for p in pages['DEMAND']:
 for li,line in enumerate(p['text'].splitlines(),1):
  if line.startswith('A. THRIFT'):section='THRIFT'
  if line.startswith('B. RURAL'):section='RURAL_COOPERATIVE'
  m=re.match(r'^(\d+)\s+(.+)$',line)
  if not m:continue
  n=int(m[1]);r=common('DEMAND',p['page'],f'DEMAND-P{p["page"]}-{section}-{n}',m[2])
  r.update(Source_Number=n,Section=section,Text_Line=li,Regulatory_Status='BSP_LISTED_WITH_DEMAND_DEPOSITS',
  Named_Checking_Product=None,Product_Availability='NOT_ESTABLISHED_BY_REGULATORY_LIST',Authorization_Grant_Date=None,
  Scope='List membership, not authorization instrument, product offer, operating-status or local branch proof')
  demand.append(r);dr.append(dict(Page=p['page'],Line=li,Section=section,Original=line))
notes=[]
for p in pages['TRANSFER']:
 active=None
 for line in p['text'].splitlines():
  m=re.match(r'^(\d{1,2})\s+(\[|BSFIs)',line)
  if m:
   active=dict(Page=p['page'],Footnote=int(m[1]),Text=line[len(m[1]):].strip());notes.append(active)
  elif active and not line.startswith('Page '):active['Text']+=' '+line
ni={r['Footnote']:r for r in notes};assert sorted(ni)==list(range(1,33))
transfer=[];tr=[];group='RURAL BANKS'
columns=[('Individual','PESONet'),('Individual','InstaPay'),('Corporate','PESONet'),('Corporate','InstaPay')]
for p in pages['TRANSFER']:
 tables=[(i,t) for i,t in enumerate(p['tables'],1) if t and len(t[0])==7 and str(t[0][0]).startswith('Name of BSP')]
 for ti,table in tables:
  section='WAIVED_ZERO' if p['page']==1 or (p['page']==2 and len(table)==19) else 'CONDITIONAL_ZERO' if p['page']==2 else 'OTHER_BSFIS'
  for ri,row in enumerate(table,1):
   if row[1] and not row[0]:group=row[1];continue
   if not row[0] or row[0].startswith('Name of BSP'):continue
   rawname=compact(row[0]);m=re.match(r'^(.*?)(\d{1,2})$',rawname);foot=int(m[2]) if m else None;name=m[1].strip() if m else rawname
   ref=f'TRANSFER-P{p["page"]}-T{ti}-R{ri}';base=common('TRANSFER',p['page'],ref,name)
   tr.append(dict(Page=p['page'],Table=ti,Row=ri,Section=section,Cells=json.dumps(row,ensure_ascii=False)))
   for ci,(client,rail) in enumerate(columns,2):
    v=compact(row[ci]);lo=hi=None;currency=None
    if v=='**':kind='SERVICE_UNAVAILABLE';availability='EXPLICITLY_NOT_AVAILABLE_FOR_THIS_CELL'
    elif v=='*':kind='RECEIVER_ONLY';availability='RECEIVER_ONLY'
    elif v=='FREE':kind='EXPLICIT_FREE';availability='AVAILABLE_AS_DISCLOSED';lo=hi=0
    elif not v:kind='MISSING';availability='UNKNOWN'
    else:
     currency='PHP' if '\u20b1' in v else 'DOLLAR_UNSPECIFIED' if '$' in v else None
     nums=re.findall(r'\d+(?:\.\d+)?',v.replace(',',''))
     if '..' in v:kind='MALFORMED_NUMERIC';availability='DISCLOSED_REQUIRES_REVIEW'
     elif len(nums) in [1,2]:lo=float(nums[0]);hi=float(nums[-1]);kind='CONDITIONAL_RANGE' if len(nums)==2 else 'FIXED_AS_DISCLOSED';availability='AVAILABLE_AS_DISCLOSED'
     else:kind='UNPARSED';availability='UNKNOWN'
    refs=([1] if section=='WAIVED_ZERO' else [8] if section=='CONDITIONAL_ZERO' else [])+([foot] if foot else [])
    if name=='Maya Bank, Inc.':refs.append(7)
    refs=list(dict.fromkeys(refs));r=dict(base)
    r.update(Evidence_ID=ref+'-C'+str(ci+1),Parent_Evidence_ID=ref,Table=ti,Table_Row=ri,PDF_Column=ci+1,
    Section=section,Institution_Group=group,Client=client,Rail=rail,Channel='Digital; specific facility not uniformly disclosed',
    Fee_Original=v,Fee_Kind=kind,Fee_Min=lo,Fee_Max=hi,Currency=currency,Availability=availability,
    Footnotes=';'.join(map(str,refs)),Conditions=' | '.join(str(n)+': '+ni[n]['Text'] for n in refs),
    Currency_Note='FREE zero is denomination-independent; dollar symbol not assumed USD',Exception=None)
    if r['Bank_ID']=='SB-044' and client=='Corporate':r['Exception']='SOURCE_CONTRADICTION: waived section ** vs conditional section FREE / PHP0-9; no winner chosen'
    if r['Bank_ID']=='SB-045' and client=='Corporate':r['Exception']='TABLE_VS_FOOTNOTE7: corporate transfers FREE until further notice; no single current tariff asserted'
    if kind=='MALFORMED_NUMERIC':r['Exception']='Source prints 110..00; numeric bounds withheld'
    if r['Exception']:r['Verification']='BSP_PUBLISHED_EXCEPTION_REQUIRES_RECONCILIATION'
    transfer.append(r)

# Cross-reference conditions from repeated institution rows without silently replacing
# the scope of either printed section.
extra_notes=defaultdict(set)
for r in transfer:
 for n in r['Footnotes'].split(';'):
  if n and int(n) not in [1,8]:extra_notes[r['Source_Bank']].add(int(n))
for r in transfer:
 r['Product_ID']=None
 r['Product_Mapping']='RAIL_CLIENT_FEE_NOT_LINKED_TO_EXISTING_PRODUCT_ID'
 other=extra_notes[r['Source_Bank']]-{int(n) for n in r['Footnotes'].split(';') if n}
 r['Related_Condition_References']=' | '.join('Other row for same institution, footnote '+str(n)+' (page '+str(ni[n]['Page'])+'): '+ni[n]['Text'] for n in sorted(other))
web=(RAW/'BSP_CARD_web_extracted.txt').read_text(encoding='utf-8')
lines={int(m[1]):m[2] for l in web.splitlines() if (m:=re.match(r'L(\d+): (.*)',l))}
starts=[0,2,7,20,24,27,38,61,62,68,78,82,86,88,91,95,100,110,118,132,148,163,199,210,247,269,283,295,306,316]
headers=[compact(c) for c in '\n'.join(lines[i] for i in range(2)).split('|')[1:]];assert len(headers)==18
card=[];cr=[];alignment=[]
for a,b in zip(starts[1:],starts[2:]):
 block='\n'.join(lines.get(i,'') for i in range(a,b));cells=[c.strip() for c in block.split('|')]
 cr.append(dict(Line_Start=a,Line_End=b-1,Cell_Count=len(cells),Text=block))
 if a in [163,306]:continue
 assert len(cells)==19,(a,len(cells))
 label=compact(cells[0]);alignment.append(dict(Start=a,End=b-1,Metric=label,Issuer_Columns=18,Status='PASS'))
 for i,(issuer,v) in enumerate(zip(headers,cells[1:]),1):
  r=common('CARD',None,f'CARD-L{a}-{b-1}-C{i}',issuer);low=compact(v).casefold()
  state='MISSING' if not v else 'NOT_APPLICABLE_REPORTED' if low in ['n/a','na','not applicable'] else 'EXPLICIT_NONE_WAIVER' if low in ['none','waived','waived for life'] else 'PUBLISHED_TEXT'
  if 'Image' in v:state='IMAGE_NOT_EXTRACTED'
  r.update(Web_Line_Start=a,Web_Line_End=b-1,Issuer_Column=i,Metric=label,
  Section='REWRITE_INTEREST' if a==295 else 'PORTFOLIO_INTEREST' if a==269 else 'PRODUCTS_PROGRAMS' if a>163 else 'FEES',
  Value_Original=v,Value_Status=state,Numeric_Value=None,Product_ID=None,
  Embedded_Effective_Date_Text='; '.join(re.findall(r'(?:[Ee]ffective)[^\n;|]{0,110}',v)),
  Product_Mapping='ISSUER_AGGREGATE_OR_SOURCE_BUNDLE_NOT_EXISTING_PRODUCT_ID',
  Access_Method='PUBLIC_WEB_TOOL_TEXT_FALLBACK_DIRECT_HTTP403',
  Scope='Undated legacy reference, not current fee certification; mixed currencies/periods/formulas retained; N/A and blank never zero')
  card.append(r)
generic=[dict(Fact='Opening amount cap',Operator='LESS_THAN_OR_EQUAL',Value=100,Currency='PHP'),
dict(Fact='No maintaining balance',Operator='SOURCE_DEFINITION',Value=None,Currency=None),
dict(Fact='No dormancy charges',Operator='SOURCE_DEFINITION',Value=None,Currency=None),
dict(Fact='Simple identification requirements',Operator='SOURCE_DEFINITION',Value=None,Currency=None)]
for r in generic:r.update(Source_URL=URL['BDA'],Page=1,As_Of='Q2 2026',Access_Date=DATE,Scope='BDA_CATEGORY_DEFINITION_ONLY_NOT_EXACT_BANK_SPECIFIC_TARIFF')
coverage=[]
for bid,b in banks.items():
 bb=[r for r in bda if r['Bank_ID']==bid];dd=[r for r in demand if r['Bank_ID']==bid];tt=[r for r in transfer if r['Bank_ID']==bid];cc=[r for r in card if r['Bank_ID']==bid]
 eligible=[r for r in tt if not r['Exception'] and r['Fee_Kind'] not in ['MISSING','UNPARSED','MALFORMED_NUMERIC']]
 coverage.append(dict(Bank_ID=bid,Bank=b['Official Bank Name'],Type=b['Bank Type'],BDA_Rows=len(bb),BDA_Names='; '.join(r['Product_Name'] for r in bb),
 Demand_Status='LISTED_REGULATORY_ONLY' if dd else 'NOT_LISTED_NO_NEGATIVE_INFERENCE' if b['Bank Type'] in ['Thrift Bank','Rural Bank','Cooperative Bank'] else 'OUTSIDE_SOURCE_BANK_TYPE_SCOPE',
 Demand_Rows=len(dd),Transfer_Cells=len(tt),Transfer_Eligible_Dated_Cells=len(eligible),
 PESONet_Outgoing_Disclosed=any(r['Rail']=='PESONet' and r['Availability']=='AVAILABLE_AS_DISCLOSED' and not r['Exception'] for r in tt),
 InstaPay_Outgoing_Disclosed=any(r['Rail']=='InstaPay' and r['Availability']=='AVAILABLE_AS_DISCLOSED' and not r['Exception'] for r in tt),
 Card_Undated_Cells=len(cc),Current_Verified_Card_Fees=0,Named_Loan_Details='NOT_ESTABLISHED_BY_THIS_COLLECTION',
 Deposit_Interest_Rates='NOT_PUBLISHED_IN_REQUESTED_SOURCES',Product_Specific_Minimum_Balance='NOT_ESTABLISHED; GENERAL_BDA_DEFINITION_SEPARATE'))
pw=openpyxl.load_workbook(ROOT/'datasets/05_Validation_Reports/Phase_01_Audit/PHASE_01_DATASET_AUDIT.xlsx',read_only=True,data_only=True)
phase1summary=getrows(pw,'Completion_Summary');followup=[]
for r in getrows(pw,'Bank_Requirements_343'):
 c=next(c for c in coverage if c['Bank_ID']==r['Bank_ID'])
 support={'D012':f"BDA rows {c['BDA_Rows']}; transfer cells {c['Transfer_Cells']}; regulatory demand rows {c['Demand_Rows']}",
 'D013':'No current named loan amount/term/eligibility/collateral details established; card programs undated',
 'D014':f"BDA name bundles {c['BDA_Rows']}; zero existing Product_ID links",
 'D015':'Current bank-specific deposit/loan interest not established; card rates undated',
 'D016':f"Dated transfer cells {c['Transfer_Cells']}; nonconflicting eligible cells {c['Transfer_Eligible_Dated_Cells']}; undated card fees withheld",
 'D017':'New evidence URL/hash/access/as-of/page or line supplied; publication/effective dates unknown',
 'D018':'Extraction/matching/semantics/integrity checked; unresolved data held'}
 r.update(Phase_02_Evidence=support[r['Requirement']],Closure='PARTIAL_RESEARCH_ONLY_ORIGINAL_REQUIREMENT_NOT_CLOSED',
 Next_Action='Collect current official bank-specific named-product disclosures; resolve product/date/condition gaps before import')
 followup.append(r)
source_register=[]
for tag in URL:
 p=SRC/('BSP_'+tag+('.html' if tag=='CARD' else '.pdf'))
 source_register.append(dict(Source=tag,URL=URL[tag],Archive=str(p.relative_to(ROOT)),SHA256=sha(p),Bytes=p.stat().st_size,
 HTTP_Status=403 if tag=='CARD' else 200,As_Of=ASOF[tag],Publication_Date=None,Effective_Date=None,Access_Date=DATE,
 Source_Compilation_Date='2026-11-12' if tag=='TRANSFER' else None,
 Access_Result='403_BODY_ONLY_PUBLIC_WEB_TEXT_ARCHIVED_SEPARATELY' if tag=='CARD' else 'ORIGINAL_PDF',
 Date_Notes='HTTP Last-Modified/PDF metadata are not assumed publication/effective dates'))
metrics=[]
for label,data in [('BDA products',bda),('Demand regulatory listing',demand),('Transfer fee cells',transfer),('Undated card cells',card)]:
 mm=[r for r in data if r['Bank_ID']];nn=len({r['Bank_ID'] for r in mm})
 metrics.append(dict(Dataset=label,Records=len(data),Matched_Records=len(mm),Canonical_Banks=nn,Denominator=49,Bank_Coverage=nn/49,
 Dated_Nonconflicting_Matched=sum(r['Verification']=='BSP_PUBLISHED_AS_OF_DATE' and not r.get('Exception') for r in mm),
 Existing_Product_ID_Links=0,Provenance_Coverage=1,Current_Financial_Verification_Rate=None,
 Definition='Bank evidence coverage, not completion of all Phase 1 fields; dated snapshots not current tariff guarantee'))
checks=[]
def check(name,ok,details):checks.append(dict(Check=name,Status='PASS' if ok else 'FAIL',Details=details))
check('Canonical banks',len(master)==49,'49 reference master entries, no edits')
check('BDA source sequence',sorted(r['Source_Number'] for r in bda)==list(range(1,173)),'172 entries across 7 pages')
for sect,n in [('THRIFT',29),('RURAL_COOPERATIVE',130)]:check('Demand sequence '+sect,sorted(r['Source_Number'] for r in demand if r['Section']==sect)==list(range(1,n+1)),str(n)+' contiguous listings')
check('Transfer row to cell reconciliation',len(transfer)==len(tr)*4,str(len(tr))+' rows x 4 columns')
check('All fee footnotes',sorted(ni)==list(range(1,33)),'32 complete multiline footnotes')
check('Card alignment',len(card)==len(alignment)*18,'18 issuers per reconstructed row; notes/trailing layout retained raw')
check('Missing/unavailable/receiver/malformed never zero',all(r['Fee_Min'] is None and r['Fee_Max'] is None for r in transfer if r['Fee_Kind'] in ['SERVICE_UNAVAILABLE','RECEIVER_ONLY','MALFORMED_NUMERIC','MISSING']),'Null bounds preserve meaning')
check('Explicit zero retained',all(r['Fee_Min']==r['Fee_Max']==0 for r in transfer if r['Fee_Kind']=='EXPLICIT_FREE'),'FREE retains zero and conditions')
check('Range bounds',all(r['Fee_Min']<=r['Fee_Max'] for r in transfer if r['Fee_Min'] is not None),'No range collapsed to flat free')
for bid in ['SB-044','SB-045']:check('Corporate exception held '+bid,all(r['Exception'] for r in transfer if r['Bank_ID']==bid and r['Client']=='Corporate'),'No silent selection/override')
check('Separate Maya EMI',all(r['Bank_ID'] is None for r in transfer if r['Source_Bank']=='Maya Philippines, Incorporated'),'Maya Bank is not EMI issuer')
check('Legacy card issuer no inheritance',all(r['Bank_ID'] is None for r in card if r['Source_Bank'] in ['CITIBANK','ROBINSONS BANK']),'No successor fees assigned')
check('Card currentness held',all(r['Verification']=='UNDATED_REFERENCE_CURRENTNESS_UNVERIFIED' for r in card),'Undated reference only')
check('Provenance populated',all(r['Source_URL'] and r['Evidence_ID'] and r['Source_SHA256'] and r['Access_Date'] for r in bda+demand+transfer+card),'URL, archive hash, access date and exact reference')
check('Canonical IDs valid',all(not r['Bank_ID'] or r['Bank_ID'] in banks for r in bda+demand+transfer+card),'No fabricated canonical banks')
check('Phase 1 gaps retained',len(followup)==343,'49 x D012-D018; no requirement closed by collection alone')
baseline=json.loads((OUT/'INPUT_INTEGRITY_BASELINE.json').read_text(encoding='utf-8'));integrity=[]
for rel,v in baseline.items():
 p=ROOT/rel;ok=sha(p)==v['sha256'] and p.stat().st_size==v['bytes']
 integrity.append(dict(File=rel,Before_SHA256=v['sha256'],After_SHA256=sha(p),Before_Bytes=v['bytes'],After_Bytes=p.stat().st_size,Status='UNCHANGED' if ok else 'CHANGED'))
 check('Input unchanged '+rel,ok,sha(p))
issues=[
('BSP01','HIGH','CARD','Direct HTTP 403','Public web tool text fallback preserved, not original HTML. Denied body archived. No access-control bypass.'),
('BSP02','HIGH','CARD','Undated legacy fees, old issuers and 2021 effective dates','All card cells held as undated reference; no current certification or inferred publication date.'),
('BSP03','HIGH','TRANSFER GoTyme corporate','Waived ** conflicts with conditional FREE / PHP0-9','Four corporate cells held; retain both sections/footnotes.'),
('BSP04','HIGH','TRANSFER Maya corporate','Footnote 7 waived until further notice vs table range','Both corporate cells held; no single current tariff.'),
('BSP05','MEDIUM','TRANSFER JP Morgan','110..00 malformed source numeric','Raw retained, numeric bounds null; not silently corrected.'),
('BSP06','MEDIUM','BDA entry 82','Bank/product column overflow','Original cells retained; unmatched and held for visual reconciliation.'),
('BSP07','HIGH','All','Absence not proof of non-offer; snapshots predate access','Unknown not No; dates and source scope explicit.'),
('BSP08','MEDIUM','BDA BPI','Explicit BPI row with old Robinsons contact/product URL','Map printed BPI institution, hold current product confirmation. No fee inheritance.'),
('BSP09','MEDIUM','CARD','Image content, currencies, formulas and periodicities','Image placeholders flagged; no forced numeric/annualized interpretation.'),
('BSP10','MEDIUM','DEMAND','Source only thrift/rural/cooperative and no named retail product','Outside-scope absence not negative authorization; list is regulatory evidence only.'),
('BSP11','MEDIUM','SB-021','Canonical legal name differs from BSP Malayan Savings name','Official website association documented; preserve master legal name unchanged.'),
('BSP12','HIGH','D013-D016','Loans, interest, product mapping and minimum balances incomplete','Carry all Phase 1 gaps forward; this collection does not close them.')]
issues=[dict(zip(['ID','Severity','Source','Issue','Disposition'],r)) for r in issues]
outputs={'bda_products':bda,'demand_regulatory_listings':demand,'transfer_fees':transfer,'credit_card_undated_reference':card,
'unmatched_institutions':list(unmatched.values()),'canonical_bank_coverage':coverage,'phase1_gap_followup':followup,'identity_alias_registry':aliasrows,'identity_matches':matches,'bda_category_definition':generic,'unresolved_issues':issues}
for name,data in outputs.items():dump(CLEAN/(name+'.json'),data);writecsv(CLEAN/(name+'.csv'),data)
for name,data in {'BDA_raw_rows':br,'DEMAND_raw_rows':dr,'TRANSFER_raw_rows':tr,'CARD_raw_rows':cr,'TRANSFER_footnotes':notes,'source_evidence':evidence,'CARD_alignment_checks':alignment}.items():dump(RAW/(name+'.json'),data);writecsv(RAW/(name+'.csv'),data)
staged={'dated_BDA_list_evidence':[r for r in bda if r['Bank_ID'] and not r['Exception']],
'dated_demand_regulatory_evidence':[r for r in demand if r['Bank_ID']],
'dated_nonconflicting_transfer_evidence':[r for r in transfer if r['Bank_ID'] and not r['Exception'] and r['Fee_Kind'] not in ['MISSING','UNPARSED','MALFORMED_NUMERIC']]}
for name,data in staged.items():dump(VER/(name+'.json'),data);writecsv(VER/(name+'.csv'),data)
(VER/'READ_ME.md').write_text('# Dated source evidence staging\n\nMatched BSP-published facts within each document as-of scope, not current product certification or final released data. No import performed. Demand entries are regulatory list evidence only. BPI legacy-linked BDA, undated cards, GoTyme and Maya corporate exceptions and malformed numeric cells remain outside these extracts. Existing Product_ID mapping is zero. Reconfirm current bank terms and resolve conditions before use.\n',encoding='utf-8')
readme=[dict(Topic=k,Definition=v) for k,v in [
('Scope','Phase 2 research staging, 49 canonical banks; no application/DB imports, original workbook edits or final dataset release.'),
('Dates','As-of separate from publication/effective/access. Q2 remains quarter precision. Access 2026-11-28 Asia/Taipei. Last-Modified is not publication.'),
('Regulatory scope','Demand list membership is not a named checking product or current offering; absence is not negative evidence.'),
('Transfer headers','Visually checked: Individual PESONet, Individual InstaPay, Corporate PESONet, Corporate InstaPay. Duplicate source sections retained.'),
('Fee semantics','FREE explicit zero with conditions; * receiver only; ** service not available for that cell; blank unknown; ranges conditional; dollars not assumed USD.'),
('Card fallback','Direct HTTP 403. Public web text retained with line spans and 18 issuer columns. Undated legacy reference; images unresolved.'),
('Identity','Exact or documented lexical/contextual aliases only. Fuzzy proposals never accepted; no parent/subsidiary collapse or successor-fee inheritance.'),
('Product mapping','BDA source name bundles and card aggregates not split into invented products. No existing Product_ID links.'),
('Metrics','Matched unique Bank_ID/49 is evidence coverage, not Phase 1 requirement completion. Dates and missing fields preserved.'),
('CSV safety','UTF-8 BOM CSV for Excel compatibility. Dangerous leading formula characters prefixed apostrophe in CSV; JSON and XLSX retain literal source strings.')]]
sheets={'Read_Me':readme,'Sources':source_register,'Coverage_Metrics':metrics,'Bank_Coverage_49':coverage,
'BDA_Products':bda,'Demand_Regulatory':demand,'Transfer_Fees':transfer,'Transfer_Footnotes':notes,'Card_Undated_Reference':card,
'BDA_Category_Definition':generic,'Source_Evidence':evidence,'Unmatched_Institutions':list(unmatched.values()),
'Identity_Matches':matches,'Identity_Aliases':aliasrows,'Phase1_Gap_Followup_343':followup,'Phase1_Baseline_Metrics':phase1summary,'Issues':issues,'Validation_Checks':checks,'Integrity':integrity,'Card_Alignment':alignment}

# Extract explicit effective-date literals without treating them as current verification.
from datetime import datetime
for r in card:
 dates=[]
 for phrase in re.findall(r'[Ee]ffective[^;\n|]{0,140}',r['Value_Original']):
  for literal in re.findall(r'[A-Z][a-z]+ \d{1,2}, \d{4}',phrase):
   try:dates.append(datetime.strptime(literal,'%B %d, %Y').date().isoformat())
   except ValueError:pass
 r['Explicit_Effective_Date_Literals']='; '.join(dict.fromkeys(dates))
fieldmetrics=[]
for label,data,fields in [
 ('BDA source fields',bda,['Source_Bank','Product_Name','Contact','Email','Product_Source_Links']),
 ('Demand source fields',demand,['Source_Bank','Source_Number','Section']),
 ('Transfer source fields',transfer,['Source_Bank','Client','Rail','Fee_Original']),
 ('Card source cells',card,['Value_Original'])]:
 for field in fields:
  substantive=sum(compact(r.get(field)).casefold() not in ['', 'n/a','na','none','not verified','unknown','pending verification'] for r in data)
  # Card explicit none is an observed fee statement, not missing.
  if label=='Card source cells':substantive=sum(r['Value_Status'] not in ['MISSING','NOT_APPLICABLE_REPORTED','IMAGE_NOT_EXTRACTED'] for r in data)
  fieldmetrics.append(dict(Dataset=label,Field=field,Substantive_Cells=substantive,Denominator=len(data),Rate=substantive/len(data),Definition='Content presence, not accuracy/currentness; card N/A/images excluded, explicit none/waiver retained'))
for tag,data in [('BDA',bda),('DEMAND',demand),('TRANSFER',transfer),('CARD',card)]:
 for field in ['Publication_Date','Effective_Date','Product_ID']:
  if field=='Product_ID' and tag=='DEMAND':continue
  fieldmetrics.append(dict(Dataset=tag,Field=field,Substantive_Cells=0,Denominator=len(data),Rate=0,Definition='Not established; demand has no product ID applicability. Card effective literals separate, not a whole-table effective date.'))
check('Transfer independent page counts',Counter(r['Page'] for r in tr)=={1:33,2:24,3:30,4:24},'111 institution rows: 33 / 24 / 30 / 24')
def fee(bid,client,rail):
 return [r['Fee_Original'] for r in transfer if r['Bank_ID']==bid and r['Client']==client and r['Rail']==rail]
check('Visual-header AUB fee positions',fee('SB-002','Individual','PESONet')==['FREE'] and fee('SB-002','Corporate','PESONet')==['\u20b18.00'],'Individual and corporate are not transposed')
check('BDO Network rail scope',fee('SB-006','Individual','PESONet')==['**'] and fee('SB-006','Individual','InstaPay')==['FREE'],'Unavailable rail not interpreted as all-bank unavailability')
check('PNB corporate PESONet',fee('SB-026','Corporate','PESONet')==['\u20b150.00'],'Column 5 in PDF, not individual InstaPay')
check('Product/program credit card alignment',any(r['Source_Bank']=='PNB ABC' and r['Metric']=='Card Product/s' and 'PNB Ze-Lo' in r['Value_Original'] for r in card),'Wrapped PNB ABC is one issuer column; 18 issuers, not 19')
check('No ambiguous accepted aliases',all(len(v)==1 for v in aliases.values()),'Normalization does not collapse two canonical IDs')
check('Unavailable transfer fee cells retained',sum(r['Fee_Kind']=='SERVICE_UNAVAILABLE' for r in transfer)==144,'Source ** tokens retained; no numeric values')
check('All staged files exclude held data',all(not r.get('Exception') for data in staged.values() for r in data),'Undated cards are not staged in 04_Verified_Data')
for name,data in [('credit_card_undated_reference',card)]:
 dump(CLEAN/(name+'.json'),data);writecsv(CLEAN/(name+'.csv'),data)
dump(OUT/'FIELD_COMPLETENESS.json',fieldmetrics);writecsv(OUT/'FIELD_COMPLETENESS.csv',fieldmetrics)
sheets['Field_Completeness']=fieldmetrics
def makeworkbook():
 w=openpyxl.Workbook();w.remove(w.active)
 for name,data in sheets.items():
  s=w.create_sheet(name);keys=list(dict.fromkeys(k for r in data for k in r));s.append(keys)
  for r in data:
   rn=s.max_row+1
   for i,k in enumerate(keys,1):
    v=r.get(k);v=json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v
    c=s.cell(rn,i,v)
    if isinstance(v,str):c.data_type='s'
    c.alignment=Alignment(vertical='top',wrap_text=True)
   s.row_dimensions[rn].height=45
  for c in s[1]:c.font=Font(bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='154EA8')
  for i,k in enumerate(keys,1):s.column_dimensions[openpyxl.utils.get_column_letter(i)].width=min(65,max(16,len(k)+2))
  s.freeze_panes='A2';s.auto_filter.ref=s.dimensions;s.sheet_view.zoomScale=85
 w.save(OUT/'PHASE_02_BSP_DATA.xlsx');return w
wb=makeworkbook()
with zipfile.ZipFile(OUT/'PHASE_02_BSP_DATA.xlsx') as z:check('Workbook CRC',z.testzip() is None,'All ZIP members readable')
rw=openpyxl.load_workbook(OUT/'PHASE_02_BSP_DATA.xlsx',read_only=True,data_only=False)
check('Workbook rows preserved',all(rw[n].max_row==len(data)+1 for n,data in sheets.items() if n!='Validation_Checks'),'Every data sheet reconciles; growing validation log checked after final save')
check('No workbook formulas',not any(c.data_type=='f' for s in rw for row in s for c in row),'Source strings are literal values')
rw.close();wb=makeworkbook()
for name,data in {'VALIDATION_RESULTS':checks,'INTEGRITY_RESULTS':integrity,'SOURCE_REGISTER':source_register,'COVERAGE_METRICS':metrics,'UNRESOLVED_ISSUES':issues}.items():dump(OUT/(name+'.json'),data);writecsv(OUT/(name+'.csv'),data)
summary=dict(bda_rows=len(bda),demand_rows=len(demand),transfer_rows=len(tr),transfer_cells=len(transfer),card_rows=len(alignment),card_cells=len(card),unmatched_names=len(unmatched),staged_counts={k:len(v) for k,v in staged.items()},passes=sum(c['Status']=='PASS' for c in checks),fails=sum(c['Status']=='FAIL' for c in checks),sheets=len(wb.sheetnames),metrics=metrics)
dump(OUT/'RUN_SUMMARY.json',summary);print(json.dumps(summary,ensure_ascii=False,indent=2))
if summary['fails']:raise SystemExit('Validation failed; inspect results')
