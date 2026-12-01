"""Offline Phase 8 integration. No application initialization or live database access."""
import ast,collections,concurrent.futures,csv,datetime as dt,hashlib,json,math,re,shutil,urllib.parse
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.formatting.rule import FormulaRule,ColorScaleRule
from openpyxl.utils import get_column_letter
ROOT=Path(__file__).resolve().parents[3]
DATA=ROOT/'datasets';P6=DATA/'03_Cleaned_Data/Phase_06_Standardization';P7=DATA/'03_Cleaned_Data/Phase_07_Validation'
OUT=DATA/'07_Final_Dataset';CHECKS=DATA/'05_Validation_Reports/Phase_08_Final_Integration';ASOF='2026-11-29'
ORIGINAL=DATA/'E_Services & products.xlsx'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def relative(p):return Path(p).relative_to(ROOT).as_posix()
def dump(p,v):
 Path(p).parent.mkdir(parents=True,exist_ok=True);Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf-8')
def compact(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'),default=str)
def cv(v):
 if v is None:return ''
 if isinstance(v,(dict,list,tuple)):return compact(v)
 if isinstance(v,(dt.date,dt.datetime)):return v.isoformat()
 return str(v)
def csv_write(p,rows,heads=None):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);heads=heads or list(dict.fromkeys(k for r in rows for k in r))
 with p.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=heads,lineterminator='\n');w.writeheader()
  for r in rows:w.writerow({k:cv(r.get(k)) for k in heads})
 return {'Path':relative(p),'Rows':len(rows),'SHA256':digest(p),'Columns':heads}
def date(v):return dt.date.fromisoformat(str(v)) if re.fullmatch(r'\d{4}-\d{2}-\d{2}',str(v or '')) else None
def join(vs):return ' | '.join(dict.fromkeys(str(v) for v in vs if v not in (None,''))) or None
def records(ws):
 it=ws.values;h=list(next(it));return [dict(zip(h,row)) for row in it if any(v is not None for v in row)]
OUT.mkdir(parents=True,exist_ok=True);CHECKS.mkdir(parents=True,exist_ok=True)
if not (CHECKS/'INPUT_BASELINE.json').exists():
 paths=[p for p in DATA.rglob('*') if p.is_file() and OUT not in p.parents and CHECKS not in p.parents and 'Phase_08_Final_Integration' not in p.parts and '__pycache__' not in p.parts]
 paths+=[ROOT/'database/phase3/final_schema.sql']
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
  baseline=list(pool.map(lambda p:{'Path':relative(p),'Bytes':p.stat().st_size,'SHA256':digest(p)},paths))
 dump(CHECKS/'INPUT_BASELINE.json',baseline)
backup=DATA/'06_Backup/Phase_08_Final_Integration/E_Services & products_ORIGINAL_BACKUP.xlsx';backup.parent.mkdir(parents=True,exist_ok=True)
if not backup.exists():shutil.copy2(ORIGINAL,backup)
assert digest(backup)==digest(ORIGINAL)=='5fd29be9519c779d31864dbd6ad7bf08b00cb9b4146483a58ce777c34b21c347'
claims=read(P7/'Claims_Reviewed.json');products=read(P7/'Products_Reviewed.json');pb={p['Product_ID']:p for p in products}
sources=read(P6/'Sources.json');sb={s['Source_Key']:s for s in sources}
banks=read(P6/'Bank_Master.json');bb={b['Bank_ID']:b for b in banks}
identities=read(P7/'Bank_Identity_Class.json');ib={b['Bank_ID']:b for b in identities}
ev={e['Record_ID']:e for e in read(P7/'Evidence_Adequacy.json')};mappings=read(P6/'Product_Mappings.json')
HOLDS={
'REC6-292F992329FD15F5':'Feed warehouse is a project/facility item, not a transaction fee.',
'REC6-0A8045F7C2FCB8DA':'General loan purposes mention placement expenses, not a bank fee schedule.',
'REC6-1D312A18B6536B6F':'Payment-channel description mentions biller/government fees, not a bank fee schedule.',
'REC6-69618BE1C8FAD2C1':'Borrower/industry eligibility list misclassified as a processing fee.',
'REC6-A0BE0E9ACAF826F2':'Permission to pre-terminate does not establish a fee or penalty.',
'REC6-45B41704E9508B64':'Permission to pre-terminate does not establish a fee or penalty.',
'REC6-E667167E27FFB83A':'Permission to pre-terminate does not establish a fee or penalty.'}
approved=[c for c in claims if c['Phase7_Status']=='VERIFIED' and not c.get('Duplicate_Of') and c['Record_ID'] not in HOLDS]
history=[c for c in claims if c['Phase7_Status']=='HISTORICAL' and not c.get('Duplicate_Of') and ev[c['Record_ID']]['Adequate_Traceable_Support']]
apids={c['Record_ID'] for c in approved};hids={c['Record_ID'] for c in history}
ac=collections.defaultdict(list);base=collections.defaultdict(list)
for c in claims:
 if c['Phase']=='BASE':base[c['Original_Record_ID']].append(c)
for c in approved:
 if c.get('Product_ID'):ac[c['Product_ID']].append(c)
for c in approved+history:
 assert ev[c['Record_ID']]['Adequate_Traceable_Support']
 s=sb[c['Source_Key']];assert digest(ROOT/s['Archive_File'])==s['Archive_SHA256']
wb=load_workbook(ORIGINAL);old={w.title:records(w) for w in wb};oldheads={w.title:[c.value for c in w[1]] for w in wb}
changes=[];lineage=collections.defaultdict(dict);header_cache={};row_cache={}
def heads(ws):
 if ws.title not in header_cache:header_cache[ws.title]={c.value:c.column for c in ws[1] if c.value is not None}
 return header_cache[ws.title]
def addcols(ws,names):
 h=heads(ws)
 for n in names:
  if n not in h:
   col=max(h.values(),default=0)+1;ws.cell(1,col,n);h[n]=col
def put(ws,row,key,v,reason='Phase 8 source-scoped integration',proof=None):
 addcols(ws,[key]);cell=ws.cell(row,heads(ws)[key]);prev=cell.value
 if prev!=v:
  cell.value=v
  changes.append({'Change ID':f'CHG8-{len(changes)+1:06}','Worksheet Name':ws.title,'Record Identifier':str(ws.cell(row,1).value),'Field Changed':key,'Original Data':prev,'Updated Data':v,'Reason for Change':reason,'Supporting Source':proof,'Date of Change':ASOF,'Verification Status':'AUDITED_TRANSFORMATION'})
def append(ws,r):
 addcols(ws,list(r))
 # Newly created blank worksheets must not acquire an empty data row.
 row=row_cache[ws.title] if ws.title in row_cache else ws.max_row+1
 row_cache[ws.title]=row+1
 for k,v in r.items():ws.cell(row,heads(ws)[k]).value=v
 return row
def annotate(ws,row,status):
 put(ws,row,'Integration Status',status);put(ws,row,'Verification Scope','Published evidence only; current offer, operation and local availability not certified')
def assign(ws,row,field,v,refs):
 if v is None:return
 put(ws,row,field,v,proof=join(refs));lineage[(ws.title,row)][field]=list(dict.fromkeys(refs))
def ct(c):
 text=str(c.get('Standardized_Text') if c.get('Standardized_Text') is not None else c.get('Raw_Value') or '')
 scope=join([c.get('Conditions'),c.get('Channel'),c.get('Client'),c.get('Financial_Basis'),c.get('Tenor'),c.get('Balance_From'),c.get('Balance_To')])
 return text+(f' [scope: {scope}]' if scope else '')
for sheet in ['Service Availability','Loan Types','Loan Product Details','Product Catalog','Interest Rates','Fees and Balances','Source Provenance','Validation']:
 ws=wb[sheet];addcols(ws,['Integration Status','Verification Scope','Field Evidence JSON'])
 for i,r in enumerate(old[sheet],2):
  annotate(ws,i,'LEGACY_REFERENCE_UNRESOLVED');bid=r.get('Bank ID')
  if bid in bb:
   for k in ['Bank Name','Official Bank Name','Registered Bank Name','Bank Category']:
    if k in r:put(ws,i,k,bb[bid]['Classification'] if k=='Bank Category' else bb[bid]['Legal_Bank_Name'] if k=='Registered Bank Name' else bb[bid]['Canonical_Bank_Name'],'Canonical normalization; regulatory conflicts retained')
mb={m['Original_Record_ID']:m for m in mappings}
for sheet,key in [('Interest Rates','Unique Rate ID'),('Fees and Balances','Unique Fee ID')]:
 ws=wb[sheet]
 for i,r in enumerate(old[sheet],2):
  rid=r[key];m=mb.get(rid)
  if m:
   put(ws,i,'Product ID',m.get('Product_ID'),'Approved identity mapping; does not verify financial value')
   put(ws,i,'Product Mapping Status',m['Mapping_Status'])
   if m.get('Product_ID'):put(ws,i,'Product Name',pb[m['Product_ID']]['Official_Product_Name'],'Canonical mapped identity')
  cs=base.get(rid,[]);statuses={c['Phase7_Status'] for c in cs}
  status='CONFLICTING' if 'CONFLICTING' in statuses else next(iter(statuses)) if len(statuses)==1 else 'UNRESOLVED'
  put(ws,i,'Verification Status',status,'Phase 7 value disposition');annotate(ws,i,'LEGACY_'+status)
  put(ws,i,'Phase 7 Claim IDs',join(c['Record_ID'] for c in cs));put(ws,i,'Approved for Current Use',False)
catalog=wb['Product Catalog'];cr={r['Unique Product ID']:i for i,r in enumerate(old['Product Catalog'],2)}
original_pids=set(cr)
selected=set(cr)|{p['Product_ID'] for p in products if p['Phase7_Identity_Result']=='SUPPORTED_PUBLISHED_IDENTITY'}|{m['Product_ID'] for m in mappings if m.get('Product_ID')}
for pid in sorted(selected):
 p=pb[pid];supported=p['Phase7_Identity_Result']=='SUPPORTED_PUBLISHED_IDENTITY'
 if pid not in cr:cr[pid]=append(catalog,{'Unique Product ID':pid,'Bank ID':p['Bank_ID']})
 row=cr[pid]
 for k,v in [('Bank Name',bb[p['Bank_ID']]['Canonical_Bank_Name']),('Bank Category',bb[p['Bank_ID']]['Classification']),('Official Product Name',p['Official_Product_Name']),('Service Type',p['Service_Category']),('Product Category',p['Original_Category']),('Product Level',p['Product_Level']),('Parent Product ID',p.get('Parent_Product_ID')),('Identity Assessment',p['Phase7_Identity_Result'])]:put(catalog,row,k,v)
 put(catalog,row,'Product Status','IDENTITY_SUPPORTED_DETAILS_PARTIAL' if supported else 'UNRESOLVED_REFERENCE_NOT_APPROVED')
 annotate(catalog,row,'PARTIALLY_VERIFIED_PUBLISHED_IDENTITY' if supported else 'LEGACY_REFERENCE_UNRESOLVED')
 put(catalog,row,'Legacy Fields Verification','Original unreferenced fields remain unverified reference; see Field Evidence JSON' if pid in original_pids else 'Blank fields are uncollected; populated fields require per-field evidence')
 if supported:
  key=p['Identity_Reason'].split(' | ')[-1];s=sb[key]
  for k,v in [('Official Product Name',p['Official_Product_Name']),('Official Product URL',s['Official_URL']),('Last Verification Date',date(s.get('Access_Date')))]:assign(catalog,row,k,v,['IDENTITY:'+pid])
 for attr,field in {'OPENING_BALANCE':'Minimum Opening Deposit','MAINTAINING_BALANCE':'Maintaining Balance','INTEREST_RATE':'Interest Rate','FEE':'Applicable Fees','ELIGIBILITY':'Eligibility Requirements','DOCUMENTARY_REQUIREMENTS':'Documentary Requirements','PUBLISHED_PRODUCT_DETAILS':'Product Description'}.items():
  group=[c for c in ac[pid] if c['Attribute']==attr]
  if group:assign(catalog,row,field,join(ct(c) for c in group),[c['Record_ID'] for c in group])
 currencies={c['Currency'] for c in ac[pid] if c.get('Currency')}
 if currencies:assign(catalog,row,'Currency',join(sorted(currencies)),[c['Record_ID'] for c in ac[pid] if c.get('Currency')])
loans=wb['Loan Product Details']
for i in range(2,loans.max_row+1):
 put(loans,i,'Verification Status','UNRESOLVED_CATEGORY_REFERENCE');put(loans,i,'Product ID',None)
for pid in sorted(selected):
 p=pb[pid]
 if not p['Service_Category'].startswith('LOAN_') or p['Phase7_Identity_Result']!='SUPPORTED_PUBLISHED_IDENTITY':continue
 row=append(loans,{'Loan ID':f'LN-{loans.max_row:04}','Bank ID':p['Bank_ID'],'Bank Name':bb[p['Bank_ID']]['Canonical_Bank_Name'],'Loan Category':p['Service_Category'],'Official Loan Product Name':p['Official_Product_Name'],'Product ID':pid,'Verification Status':'IDENTITY_SUPPORTED_DETAILS_PARTIAL'})
 annotate(loans,row,'PARTIALLY_VERIFIED_PUBLISHED_IDENTITY');assign(loans,row,'Official Loan Product Name',p['Official_Product_Name'],['IDENTITY:'+pid])
 for attr,field in [('ELIGIBILITY','Eligibility'),('DOCUMENTARY_REQUIREMENTS','Documentary Requirements'),('COLLATERAL_REQUIREMENTS','Collateral Requirements'),('INTEREST_RATE','Interest Rate'),('FEE','Processing Fees'),('LOAN_AMOUNT','Published Loan Amount'),('LOAN_TERM','Published Loan Term')]:
  group=[c for c in ac[pid] if c['Attribute']==attr and (attr!='FEE' or 'processing' in c['Field'].lower())]
  if group:assign(loans,row,field,join(ct(c) for c in group),[c['Record_ID'] for c in group])
 key=p['Identity_Reason'].split(' | ')[-1];s=sb[key]
 assign(loans,row,'Official Source URL',s['Official_URL'],['IDENTITY:'+pid]);assign(loans,row,'Last Verification Date',date(s.get('Access_Date')),['IDENTITY:'+pid])
 put(loans,row,'Notes','Amount/term text retained in published columns; numeric bounds not inferred from mixed units. Blank details require collection.')
financial={};nr=len(old['Interest Rates'])+1;nf=len(old['Fees and Balances'])+1
feeattrs={'FEE','OPENING_BALANCE','MAINTAINING_BALANCE','MIN_EARNING_BALANCE','VIRTUAL_CARD_ACTIVATION_DEPOSIT'}
for c in approved+history:
 a=c['Attribute'];s=sb[c['Source_Key']];pid=c.get('Product_ID');status=c['Phase7_Status']
 common={'Bank ID':c['Bank_ID'],'Bank Name':bb[c['Bank_ID']]['Canonical_Bank_Name'],'Product ID':pid,'Product Name':pb[pid]['Official_Product_Name'] if pid else None,'Currency':c.get('Currency'),'Effective Date':date(c.get('Effective_Date')),'Official Source URL':s['Official_URL'],'Access Date':date(c.get('Access_Date')),'Verification Status':status,'Claim ID':c['Record_ID'],'Record Scope':c['Record_Scope'],'Temporal Status':c.get('Phase7_Temporal_Status'),'Import Readiness':'STAGING_ONLY_NOT_OPERATIONALLY_APPROVED','Approved for Current Use':False}
 if a=='INTEREST_RATE':
  rid=f'RT-{nr:04}';nr+=1;ws=wb['Interest Rates']
  r={**common,'Unique Rate ID':rid,'Bank Category':bb[c['Bank_ID']]['Classification'],'Product Category':pb[pid]['Service_Category'] if pid else None,'Published Interest Rate':c.get('Raw_Value'),'Published Rate Period':c.get('Rate_Period'),'Rate Type':c.get('Financial_Basis'),'Term / Balance Tier':join([c.get('Tenor'),c.get('Balance_From'),c.get('Balance_To'),c.get('Tier_Application')]),'Expiration Date':date(c.get('Expiration_Date')),'Source Type':'Official archived published claim','Disclosure Notes':join([c.get('Conditions'),c.get('Numeric_Qualifier'),c.get('Phase7_Temporal_Status')])}
  if c.get('Rate_Period')=='PER_ANNUM':r['Annual Interest Rate (%)']=c.get('Numeric_Value')
  r['Minimum Interest Rate (%)']=c.get('Numeric_Min');r['Maximum Interest Rate (%)']=c.get('Numeric_Max')
 elif a in feeattrs:
  rid=f'FEE-{nf:04}';nf+=1;ws=wb['Fees and Balances']
  r={**common,'Unique Fee ID':rid,'Fee Category':a,'Fee Name':c['Field'],'Fee Amount / Schedule':c.get('Raw_Value') if a=='FEE' else None,'Charging Frequency':c.get('Fee_Frequency'),'Fee Conditions':join([c.get('Conditions'),c.get('Channel'),c.get('Client'),c.get('Customer_Type')]),'Minimum Opening Deposit':c.get('Raw_Value') if a=='OPENING_BALANCE' else None,'Maintaining Balance':c.get('Raw_Value') if a=='MAINTAINING_BALANCE' else None,'Minimum Balance to Earn Interest':c.get('Raw_Value') if a=='MIN_EARNING_BALANCE' else None,'Other Deposit Requirement':c.get('Raw_Value') if a=='VIRTUAL_CARD_ACTIVATION_DEPOSIT' else None,'Value Unit':c.get('Unit'),'Notes':join([c.get('Numeric_Qualifier'),c.get('Phase7_Temporal_Status')])}
 else:continue
 row=append(ws,r);financial[c['Record_ID']]=(ws.title,rid,row);annotate(ws,row,'VERIFIED_PUBLISHED_CLAIM' if status=='VERIFIED' else 'HISTORICAL_NOT_CURRENT')
 for k,v in r.items():
  if v is not None:lineage[(ws.title,row)][k]=[c['Record_ID']]
svcmap={'CARD_CREDIT':'Credit Cards','CARD_DEBIT':'Debit Cards','SERVICE_REMITTANCE':'Remittance','SERVICE_DIGITAL':'Digital Banking','LOAN_MICROFINANCE':'Microfinance'}
loanmap={'LOAN_HOUSING':'Housing or Home Loan','LOAN_BUSINESS':'Business Loan','LOAN_AGRICULTURAL':'Agricultural Loan','LOAN_MICROFINANCE':'Microfinance Loan','LOAN_VEHICLE':'Auto Loan'}
for sheet in ['Service Availability','Loan Types']:
 ws=wb[sheet]
 for row,r in enumerate(old[sheet],2):
  bid=r['Bank ID'];groups=collections.defaultdict(list)
  for pid in sorted(selected):
   p=pb[pid];cat=p['Service_Category']
   if p['Bank_ID']!=bid or p['Phase7_Identity_Result']!='SUPPORTED_PUBLISHED_IDENTITY':continue
   field=('Deposits' if cat.startswith('DEPOSIT_') else 'Loans' if cat.startswith('LOAN_') else svcmap.get(cat)) if sheet=='Service Availability' else loanmap.get(cat)
   if sheet=='Loan Types' and cat=='LOAN_VEHICLE' and not re.search(r'\b(auto|car|automobile)\b',p['Official_Product_Name'],re.I):field=None
   if field:groups[field].append(pid)
  for field,pids in groups.items():assign(ws,row,field,'Published named offering; current/local availability unverified',['IDENTITY:'+p for p in pids])
  if groups:
   pid=next(iter(groups.values()))[0];p=pb[pid];s=sb[p['Identity_Reason'].split(' | ')[-1]]
   assign(ws,row,'Official Service Source URL' if sheet=='Service Availability' else 'Official Source URL',s['Official_URL'],['IDENTITY:'+pid]);assign(ws,row,'Last Verification Date',date(s.get('Access_Date')),['IDENTITY:'+pid])
   put(ws,row,'Verification Status','PARTIAL_PUBLISHED_OFFERS_OTHER_CELLS_UNRESOLVED');annotate(ws,row,'PARTIALLY_VERIFIED_PUBLISHED_OFFERINGS')
  else:put(ws,row,'Verification Status','UNRESOLVED_REFERENCE')
master=wb.create_sheet('Bank Master')
for b in banks:
 x=ib[b['Bank_ID']]
 append(master,{'Bank ID':b['Bank_ID'],'Canonical Bank Name':b['Canonical_Bank_Name'],'Legal Bank Name':b['Legal_Bank_Name'],'Canonical Classification':b['Classification'],'BSP Classification':x['BSP_Classification'],'Classification Result':x['Classification_Result'],'Official Website':b['Official_Website'],'BSP Institution ID':x['BSP_Institution_ID'],'BSP Record Modified':x['BSP_Record_Modified'],'Source URL':x['Source_URL'],'Archive File':x['Source_File'],'Archive Access Date':date(x['Archive_Access_Date']),'Fresh Source Check':x['Fresh_BSP_GET'],'Operating Status Scope':'No operating-status change; identity/classification reference only','Integration Status':'CONFLICTING_CLASSIFICATION' if x['Classification_Result']!='MATCH' else 'REGULATORY_IDENTITY_REFERENCE'})
audit=wb.create_sheet('Integration Claims')
for c in claims:
 cid=c['Record_ID'];t=financial.get(cid)
 disposition='DUPLICATE_EXCLUDED' if c.get('Duplicate_Of') else 'UNRESOLVED_ATTRIBUTE_MAPPING' if cid in HOLDS else 'INTEGRATED_PUBLISHED_CLAIM' if cid in apids else 'INTEGRATED_SUPPORTED_HISTORY' if cid in hids else 'AUDIT_ONLY_'+c['Phase7_Status']
 append(audit,{'Claim ID':cid,'Bank ID':c['Bank_ID'],'Product ID':c.get('Product_ID'),'Attribute':c['Attribute'],'Field':c['Field'],'Raw Value':c.get('Raw_Value'),'Phase 7 Status':c['Phase7_Status'],'Final Disposition':disposition,'Reason':HOLDS.get(cid) or c['Phase7_Reason'],'Duplicate Of':c.get('Duplicate_Of'),'Conflict Group':c.get('Conflict_Group'),'Final Worksheet':t[0] if t else 'Product Catalog / Source Provenance' if cid in apids else 'Integration Claims','Final Record ID':t[1] if t else c.get('Product_ID'),'Source Key':c['Source_Key'],'Evidence Locator':c.get('Evidence_Locator'),'Raw Reference':c.get('Raw_Ref'),'Effective Date':date(c.get('Effective_Date')),'Temporal Status':c.get('Phase7_Temporal_Status'),'Verification Scope':c.get('Verification_Scope'),'Raw Claim JSON':compact(c)})
mapping=wb.create_sheet('Record Mapping')
for m in mappings:append(mapping,m)
prov=wb['Source Provenance'];pn=max(int(str(r['Unique Source ID']).split('-')[-1]) for r in old['Source Provenance'] if re.fullmatch(r'SRC-\d+',str(r['Unique Source ID'])))+1
def provenance(cid,bid,pid,key,locator,value,req,status,related,scope,effective=None,expiry=None):
 global pn
 s=sb[key]
 r={'Unique Source ID':f'SRC-{pn:04}','Bank ID':bid,'Product ID':pid,'Related Record ID':related,'Dataset Requirement ID':req,'Bank Name':bb[bid]['Canonical_Bank_Name'],'Product Name':pb[pid]['Official_Product_Name'] if pid else None,'Source Title':key,'Source URL':s['Official_URL'],'Source Type':'OFFICIAL_ARCHIVED_PUBLICATION','Published Date':date(s.get('Publication_Date')),'Effective Date':date(effective),'Expiration Date':date(expiry),'Access Date':date(s.get('Access_Date')),'Relevant Page or Section':locator,'Supporting Evidence':value,'Disclosure Notes':scope,'Verification Status':status,'Confidence Level':'PUBLICATION_SUPPORT_ONLY','Claim ID':cid,'Source Key':key,'Archive File':s.get('Archive_File'),'Archive SHA256':s.get('Archive_SHA256'),'Integration Status':status,'Verification Scope':scope}
 pn+=1;row=append(prov,r);lineage[('Source Provenance',row)]={k:[cid] for k,v in r.items() if v is not None}
for c in approved+history:
 t=financial.get(c['Record_ID'])
 req='D015' if c['Attribute']=='INTEREST_RATE' else 'D016' if c['Attribute'] in feeattrs else 'D013' if c.get('Product_ID') and pb[c['Product_ID']]['Service_Category'].startswith('LOAN_') else 'D014'
 provenance(c['Record_ID'],c['Bank_ID'],c.get('Product_ID'),c['Source_Key'],c.get('Evidence_Locator'),c.get('Raw_Value'),req,c['Phase7_Status'],t[1] if t else c.get('Product_ID') or c['Record_ID'],c['Verification_Scope'],c.get('Effective_Date'),c.get('Expiration_Date'))
for pid in sorted(selected):
 p=pb[pid]
 if p['Phase7_Identity_Result']=='SUPPORTED_PUBLISHED_IDENTITY':
  provenance('IDENTITY:'+pid,p['Bank_ID'],pid,p['Identity_Reason'].split(' | ')[-1],p.get('Evidence_Locator'),p['Official_Product_Name'],'D014','IDENTITY_SUPPORTED',pid,'Product identity only; no blanket terms/availability verification')
val=wb['Validation']
for i in range(2,val.max_row+1):put(val,i,'Validation Status','LEGACY_REASSESSED_SEE_PHASE7_NO_AUTO_CLOSURE')
for cid,reason in HOLDS.items():
 c=next(c for c in claims if c['Record_ID']==cid)
 append(val,{'Validation ID':'VAL8-'+cid,'Requirement ID':'D016','Bank ID':c['Bank_ID'],'Product ID':c.get('Product_ID'),'Affected Field':c['Field'],'Issue Type':'SEMANTIC_ATTRIBUTE_MISMATCH','Issue Description':reason,'Original Value':c['Raw_Value'],'Corrected Value':'Retained in audit; excluded from financial data','Severity':'High','Resolution':'Correct attribute requires review; no fee value invented','Source URL':sb[c['Source_Key']]['Official_URL'],'Verification Date':date(ASOF),'Validation Status':'UNRESOLVED_HELD_FROM_FEES','Integration Status':'AUDIT_HOLD'})
for x in identities:
 if x['Classification_Result']=='MATCH':continue
 append(val,{'Validation ID':'VAL8-CLASS-'+x['Bank_ID'],'Requirement ID':'D018','Bank ID':x['Bank_ID'],'Affected Field':'Canonical Classification','Issue Type':'REGULATORY_CLASSIFICATION_CONFLICT','Issue Description':'Canonical '+x['Canonical_Classification']+'; BSP '+x['BSP_Classification'],'Original Value':x['Canonical_Classification'],'Severity':'High','Resolution':'Canonical classification retained; reconciliation pending','Source URL':x['Source_URL'],'Verification Date':date(ASOF),'Validation Status':'UNRESOLVED','Integration Status':'CONFLICTING'})
append(val,{'Validation ID':'VAL8-PRIOR-REGISTERS','Requirement ID':'D018','Affected Field':'All earlier issue cohorts','Issue Type':'PRIOR_REASSESSMENT_REFERENCE','Issue Description':'13832 overlapping core findings plus 2202 supplemental gaps reassessed in Phase 7; not unique defect counts','Resolution':'Full prior registers exported; no automatic closure','Verification Date':date(ASOF),'Validation Status':'OPEN_FINDINGS_PRESERVED'})
coverage=wb['Bank Coverage']
for i,r in enumerate(old['Bank Coverage'],2):
 bid=r['Bank ID']
 for sheet,field in [('Interest Rates','Interest Rate Rows'),('Product Catalog','Product Catalog Rows'),('Fees and Balances','Fee & Balance Rows'),('Source Provenance','Source Provenance Rows')]:put(coverage,i,field,sum(x.get('Bank ID')==bid for x in records(wb[sheet])),'Actual final row count; not verification')
 put(coverage,i,'Verification Status','ROW_COVERAGE_NOT_COMPLETE_PRODUCT_UNIVERSE');put(coverage,i,'Supported Product Identities',sum(p['Bank_ID']==bid and p['Phase7_Identity_Result']=='SUPPORTED_PUBLISHED_IDENTITY' for p in products));put(coverage,i,'Approved Published Claims',sum(c['Bank_ID']==bid for c in approved))
for (sheet,row),v in lineage.items():put(wb[sheet],row,'Field Evidence JSON',compact(v))
ns={'re':re,'math':math,'urllib':__import__('urllib')}
tree=ast.parse((DATA/'05_Validation_Reports/Phase_01_Audit/audit_workbook.py').read_text(encoding='utf-8'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {'text','urls','clean_url','state','known'}],type_ignores=[]),'<phase1-profile>','exec'),ns)
a1=load_workbook(DATA/'05_Validation_Reports/Phase_01_Audit/PHASE_01_DATASET_AUDIT.xlsx',read_only=True,data_only=True)
profiles=json.loads(next(r[1] for r in a1['Read_Me'].values if r[0]=='Primary profiles'))
def known(v,f):
 if isinstance(v,str) and v in {'NOT_DISCLOSED','NOT_ESTABLISHED','NOT_APPLICABLE','UNRESOLVED','NOT_VERIFIED','UNKNOWN'}:return False
 return ns['known'](v,f)
reqs={'Service Availability':'D012','Loan Types':'D013','Loan Product Details':'D013','Product Catalog':'D014','Interest Rates':'D015','Fees and Balances':'D016','Source Provenance':'D017','Validation':'D018'}
metrics=[]
for sheet,profile in profiles.items():
 before=old[sheet];after=records(wb[sheet]);bn=sum(known(r.get(k),k) for r in before for k in profile);an=sum(known(r.get(k),k) for r in after for k in profile)
 support=sum(known(r.get(k),k) and k in lineage.get((sheet,i),{}) for i,r in enumerate(after,2) for k in profile)
 mapped=sum(r.get('Product ID') in pb for r in after);supported=sum(r.get('Product ID') in pb and pb[r['Product ID']]['Phase7_Identity_Result']=='SUPPORTED_PUBLISHED_IDENTITY' for r in after)
 metrics.append({'Requirement':reqs[sheet],'Dataset':sheet,'Before Rows':len(before),'After Rows':len(after),'Added Rows':len(after)-len(before),'Profile Fields':len(profile),'Before Substantive Cells':bn,'Before Denominator':len(before)*len(profile),'Before Field Completeness':bn/(len(before)*len(profile)),'After Substantive Cells':an,'After Denominator':len(after)*len(profile),'After Field Completeness':an/(len(after)*len(profile)),'Source Supported Profile Cells':support,'Source Supported Cell Rate':support/(len(after)*len(profile)),'Source Support Among Populated Cells':support/an if an else None,'Banks With Rows':len({r.get('Bank ID') for r in after if r.get('Bank ID') in bb}),'Canonical Bank Denominator':49,'Mapped Rows':mapped if sheet in {'Interest Rates','Fees and Balances','Loan Product Details'} else None,'Identity Supported Mapped Rows':supported if sheet in {'Interest Rates','Fees and Balances','Loan Product Details'} else None,'Mapping Rate':mapped/len(after) if sheet in {'Interest Rates','Fees and Balances','Loan Product Details'} else None,'Metric Scope':'Substantive population is not verification; new granular rows change denominators. Total offered-product universe unknown.'})
compare=wb.create_sheet('Completion Comparison')
for m in metrics:append(compare,m)
complete=wb['Completion']
for i,r in enumerate(old['Completion'],2):
 req=r['ID'];group=[m for m in metrics if m['Requirement']==req];den=sum(m['After Denominator'] for m in group);num=sum(m['After Substantive Cells'] for m in group);sup=sum(m['Source Supported Profile Cells'] for m in group)
 vals={'Status':'PARTIAL_PUBLISHED_EVIDENCE_NOT_CURRENT_CERTIFICATION','Total Expected Records':49 if req=='D012' else 'UNKNOWN_OPEN_UNIVERSE' if req in {'D013','D014','D015','D016'} else 'TRACEABILITY_LOG' if req=='D017' else 'ISSUE_LOG_NOT_FACT_VERIFICATION','Total Collected Records':sum(m['After Rows'] for m in group),'Total Verified Records':None,'Total Unverified Records':None,'Total Missing Records':None,'Completion Percentage':num/den,'Verification Percentage':sup/den,'Remaining Issues':'Current terms, effective dates, local availability and unresolved values require evidence; see Validation and Integration Claims','Evidence / remaining work':'Completion = populated substantive profile cells / profile denominator. Verification = source-supported profile cells / same denominator. No whole-row verification inferred.','Substantive Cells':num,'Profile Cell Denominator':den,'Source Supported Cells':sup,'Verified Record Count Scope':'Not calculated: individual claims/identities are not wholly verified products'}
 for k,v in vals.items():put(complete,i,k,v,'Recalculated actual Phase 8 worksheet metrics')
for key,description in [('Field Evidence JSON','Only named fields have traceable publication support. Retained legacy unreferenced fields remain unverified.'),('Integration Claims','All 5458 Phase 7 occurrences retained, with raw JSON, statuses, duplicate/conflict flags and final dispositions.'),('Bank Master','Canonical IDs/classes retained; four BSP disagreements explicit; no operating-status inference.'),('Record Mapping','Original-cohort mappings never verify financial values.'),('Completion Comparison','Phase 1 classifier reapplied; new granular rows change denominators.'),('Completion / Verification Percentage','Numeric fractions displayed as percentages. Verification = supported cells, not wholly verified rows.'),('Fees and Balances / Validation','Original names preserved; implement requested Fees and Minimum Balances / Data Validation worksheets.')]:
 append(wb['Data Dictionary'],{'Worksheet Name':key,'Column Name':key,'Description':description,'Data Type':'Text / documented metric','Required or Optional':'Metadata','Source':'Phase 8'})
for m in metrics:append(wb['Data Quality Summary'],{'Metric':'Phase8 '+m['Dataset']+' source-supported cells','Value':m['Source Supported Profile Cells'],'Notes':'Denominator '+str(m['After Denominator'])+'; publication support only'})
for r in changes:append(wb['Change Log'],r)
for ws in wb:
 ws.freeze_panes='A2';ws.auto_filter.ref=ws.dimensions;ws.sheet_view.showGridLines=False;ws.print_title_rows='1:1';ws.sheet_properties.tabColor='1764C0' if ws.title in reqs or ws.title=='Completion' else '148878';ws.row_dimensions[1].height=32
 for cell in ws[1]:
  cell.font=Font(name='Calibri',bold=True,color='FFFFFF',size=11);cell.fill=PatternFill('solid',fgColor='174A7E');cell.alignment=Alignment(wrap_text=True,vertical='center')
 for name,col in heads(ws).items():
  mx=max((len(str(ws.cell(row,col).value or '')) for row in range(1,min(ws.max_row,80)+1)),default=10)
  ws.column_dimensions[get_column_letter(col)].width=min(58,max(14,min(mx+2,42) if not any(t in str(name) for t in ['Notes','Evidence','Description','JSON','Raw Value']) else 58))
 for row in ws.iter_rows(min_row=2):
  for cell in row:
   cell.font=Font(name='Calibri',size=10,color='24364B');cell.alignment=Alignment(wrap_text=True,vertical='top')
   if isinstance(cell.value,(dt.date,dt.datetime)):cell.number_format='yyyy-mm-dd'
   if isinstance(cell.value,str):
    if len(cell.value)>32767:raise ValueError('Excel safe length exceeded '+ws.title+'!'+cell.coordinate)
    if cell.data_type=='f':cell.data_type='s'
  ws.row_dimensions[row[0].row].height=42 if ws.title not in {'Integration Claims','Change Log'} else 36
 for name,col in heads(ws).items():
  letter=get_column_letter(col);rng=f'{letter}2:{letter}{ws.max_row}'
  if name in {'Completion Percentage','Verification Percentage','Before Field Completeness','After Field Completeness','Source Supported Cell Rate','Source Support Among Populated Cells','Mapping Rate'}:
   for row in range(2,ws.max_row+1):ws.cell(row,col).number_format='0.00%'
   ws.conditional_formatting.add(rng,ColorScaleRule(start_type='num',start_value=0,start_color='FDE8E8',end_type='num',end_value=1,end_color='D7EEE7'))
  if 'Status' in str(name) or name in {'Final Disposition','Classification Result'}:
   for word,color in [('UNRESOLVED','FDE8E8'),('CONFLICT','FDE8E8'),('HISTORICAL','FFF2CC'),('VERIFIED','E0EFEA')]:
    ws.conditional_formatting.add(rng,FormulaRule(formula=[f'ISNUMBER(SEARCH("{word}",{letter}2))'],fill=PatternFill('solid',fgColor=color),stopIfTrue=True))
final=OUT/'E_Services & products.xlsx';wb.save(final)
inventory=[]
for ws in wb:inventory.append(csv_write(OUT/'review_csv'/(re.sub(r'[^A-Za-z0-9]+','_',ws.title).strip('_')+'.csv'),records(ws),list(heads(ws))))
for name,path in [('Reviewed_Claims',P7/'Claims_Reviewed.json'),('Source_Registry',P6/'Sources.json'),('Original_Raw_Records',P6/'Raw_Records.json'),('Product_ID_Registry',P6/'PRODUCT_ID_REGISTRY.json'),('Prior_Issues_Reinvestigated',P7/'Issues_Reinvestigated.json'),('Prior_Supplemental_Gaps',P7/'Additional_Prior_Gap_Review.json')]:
 value=read(path)
 if isinstance(value,dict):value=[{'Registry Key':k,'Registry Value':v} for k,v in value.items()]
 inventory.append(csv_write(OUT/'review_csv'/(name+'.csv'),value))
inventory.append(csv_write(OUT/'approved_data/Published_Claims.csv',approved))
inventory.append(csv_write(OUT/'approved_data/Supported_Historical_Claims.csv',history))
inventory.append(csv_write(OUT/'approved_data/Supported_Product_Identities.csv',[p for p in products if p['Phase7_Identity_Result']=='SUPPORTED_PUBLISHED_IDENTITY']))
dump(CHECKS/'METRICS.json',metrics);dump(CHECKS/'TRANSFORMATIONS.json',changes);dump(CHECKS/'SEMANTIC_HOLDS.json',[{'Claim_ID':k,'Reason':v} for k,v in HOLDS.items()])
dump(CHECKS/'BUILD_RESULT.json',{'Original_SHA256':digest(ORIGINAL),'Backup':relative(backup),'Backup_SHA256':digest(backup),'Final_Workbook':relative(final),'Final_Workbook_SHA256':digest(final),'Sheets':{w.title:w.max_row-1 for w in wb},'Approved_Claims':len(approved),'Phase7_Verified_Claims':1190,'Semantic_Holds':len(HOLDS),'Supported_Historical_Claims':len(history),'Supported_Identities':517,'Corrections':len(changes),'CSV_Files':inventory,'As_Of':ASOF,'Live_Database_Accessed':False})
print(compact({'Workbook':relative(final),'Approved_Claims':len(approved),'History':len(history),'Catalog_Rows':catalog.max_row-1,'CSV_Files':len(inventory),'Audited_Changes':len(changes)}))
