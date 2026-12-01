"""Validate Phase 6 outputs independently of the builder; no database connections."""
import csv,hashlib,json,re,zipfile,concurrent.futures
from collections import Counter,defaultdict
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.styles import Font,PatternFill
ROOT=Path(__file__).resolve().parents[3];TAG='Phase_06_Standardization'
C=ROOT/'datasets/03_Cleaned_Data'/TAG;OUT=Path(__file__).parent
def rd(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
tests=[]
def check(name,ok,detail):tests.append({'Test':name,'Result':'PASS' if ok else 'FAIL','Detail':detail})
products=rd(C/'Products.json');PM={p['Product_ID']:p for p in products}
claims=rd(C/'Claims_All.json');raw=rd(C/'Raw_Records.json');R={r['Raw_Ref']:r for r in raw}
sources=rd(C/'Sources.json');SM={s['Source_Key']:s for s in sources}
mapping=rd(C/'Product_Mappings.json');metrics=rd(OUT/'NORMALIZATION_METRICS.json')
bank=rd(C/'Bank_Master.json');BM={r['Bank_ID']:r for r in bank}
reg=rd(C/'PRODUCT_ID_REGISTRY.json');prior=rd(ROOT/'datasets/03_Cleaned_Data/Phase_05_Digital_Banks/PRODUCT_ID_REGISTRY.json')
check('Canonical49banks',len(bank)==49 and set(BM)=={f'SB-{i:03d}' for i in range(1,50)},'Existing IDs only')
check('Unique product identifiers',len(PM)==len(products),'Catalog versions collapsed by existing ID, originals retained')
check('Prior registry reservations unchanged',all(reg.get(k)==v for k,v in prior.items()),'No previous product ID/key reassignment')
check('Seven identity additions above prior maximum',len(products)-len({p['Product_ID'] for p in products if p['Source_Phase']!='P6'})==7 and all(int(p['Product_ID'].split('-')[1])>max(int(v.split('-')[1]) for v in prior.values()) for p in products if p['Source_Phase']=='P6'),'Evidence-backed AUB/RCBC/Security identities and two Metrobank child products')
check('All product bank references valid',all(p['Bank_ID'] in BM for p in products),'No fabricated banks')
check('All claim bank/product references valid',all(r['Bank_ID'] in BM and (not r['Product_ID'] or PM[r['Product_ID']]['Bank_ID']==r['Bank_ID']) for r in claims),'No cross-bank product assignment')
check('Claim IDs unique',len({r['Record_ID'] for r in claims})==len(claims),'No ID collision across phases')
check('Source keys unique',len(SM)==len(sources),'Phase namespaces preserve repeated capture IDs')
check('All claims have source/raw references',all(r['Source_Key'] in SM and r['Raw_Ref'] in R for r in claims),'Source and immutable input-row links')
check('Every raw-row checksum matches',all(hashlib.sha256(r['Raw_Values_JSON'].encode()).hexdigest()==r['Raw_SHA256'] for r in raw),'Raw JSON values unchanged after capture')
check('Original335rate cohort reconciled',next(m for m in metrics['Mapping'] if m['Dataset']=='Original Interest Rates')['Previously_Unmapped']==335,'Original NotMapped count reproduced')
check('Original64fee cohort reconciled',next(m for m in metrics['Mapping'] if m['Dataset']=='Original Fees and Balances')['Previously_Unmapped']==64,'Original NotMapped count reproduced')
for ds,total in [('Original Interest Rates',335),('Original Fees and Balances',64)]:
 m=next(x for x in metrics['Mapping'] if x['Dataset']==ds)
 check('Mapping arithmetic: '+ds,m['New_Supported_Product_Links']+m['Still_Unmapped_From_Original_Cohort']==total,'New mapped plus unresolved equals original cohort; withdrawn links reported separately')
check('No mapping upgrades financial verification',all(x['Financial_Verification_Changed_By_Mapping'] is False for x in mapping),'Identity evidence does not verify amounts')
check('No category-only loan guessed to product',all(not m['Product_ID'] for m in mapping if m['Dataset']=='Original Loan Details'),'All69originalrowsarecategorydisclosures; named research loans retain IDs separately')
check('BSP issuer/rail scopes not forced to products',all(not r['Product_ID'] for r in claims if r['Phase']=='P2'),'Named BDA links live in service evidence; generic issuer/rail fees remain bank-scoped')
check('Unspecified mappings remain unassigned',all(not m['Product_ID'] for m in mapping if re.search(r'unspecified|not yet collected|no published',str(m['Original_Product_Name']),re.I)),'No match from classification or similarity')
check('Canonical names and classifications consistent',all(r['Bank_Name']==BM[r['Bank_ID']]['Canonical_Bank_Name'] and r['Classification']==BM[r['Bank_ID']]['Classification'] for r in claims),'Master source used uniformly')
check('Not applicable never zeroed',all(r['Numeric_Value'] is None for r in claims if r['Value_State']=='NOT_APPLICABLE'),'Explicit N/A retained separately')
check('Simple percentage parsing precise',any(r['Numeric_Value']==0.0625 for r in claims),'Published0.0625not rounded/converted')
check('Composite financial schedules retained',all(r['Numeric_Value'] is None for r in claims if r['Numeric_Parsing']=='TEXT_SCHEDULE_RETAINED' and r['Phase']!='P2'),'No first-number extraction from composite text')
check('No currency conversion',all(r['Currency'] in [None,'PHP','USD','CNY','JPY','EUR','GBP','SGD','AUD','HKD','NZD','CHF','CAD'] for r in claims),'ISO codes only; unknown/multiple denominations remain blank')
check('ExplicitUSDamount overrides genericPHPcolumn',all(r['Currency']=='USD' and r['Currency_Status']=='EXPLICIT_VALUE_OVERRIDES_METADATA' for r in claims if r['Phase']=='BASE' and r['Original_Record_ID'] in ['FEE-0073','FEE-0074'] and r['Attribute']=='OPENING_BALANCE'),'USD2000/10000denominations preserved; no currency conversion or amount selection')
check('Originalloan categories remain distinct',len({r['Original_Record_ID'] for r in claims if r['Record_Scope']=='BANK_LOAN_CATEGORY_ONLY' and not r['Duplicate_Of']})==69,'Different category disclosures not collapsed as duplicate missing values')
check('Monthly loan rate not annualized',any(r['Phase']=='P5' and r['Numeric_Value']==.83 and r['Rate_Period']=='PER_MONTH' and r['Financial_Basis']=='MONTHLY_ADD_ON_PERCENT' for r in claims),'Maya0.83monthlyaddon preserved')
check('UNOexpiredbonus historical',all(r['Value_State']=='HISTORICAL' for r in claims if r.get('Promo_End')=='2026-10-31'),'Oct31expiry excluded from source-verified view')
check('Maya goals marginalpromo remains scoped',all(r.get('Tier_Application')=='MARGINAL_PORTION_ONLY' and r.get('Promo_End')=='2026-12-31' for r in claims if r['Phase']=='P5' and r['Product_ID']=='PRD-0034' and r['Attribute']=='INTEREST_RATE'),'No whole-balance8% conversion')
check('Securityundatedversions quarantined',all(r['Value_State']=='CONFLICTING' for r in claims if r['Conflict_Group']=='CF6-SECURITY-VERSIONS'),'Identity linked, competing indicative rates not selected')
check('All conflicting values have group',all(r['Conflict_Group'] for r in claims if r['Value_State']=='CONFLICTING'),'Visible conflict register linkage')
check('BPI different currency rates not conflated',any(r['Phase']=='P4' and r['Original_Record_ID']=='P4C-000088' and r['Currency']=='PHP' and r['Numeric_Value']==.125 and r['Value_State']=='VERIFIED' for r in claims) and any(r['Phase']=='P4' and r['Original_Record_ID']=='P4C-000117' and r['Currency']=='USD' and r['Numeric_Value']==.1 and r['Value_State']=='VERIFIED' for r in claims),'Same official tables explicitly denominate the respective balance columns')
check('Metrobank distinct named product minima',all(PM[r['Product_ID']]['Official_Product_Name']=='AccountOne Checking Account' for r in claims if r['Phase']=='P4' and r['Original_Record_ID']=='P4C-001809') and all(PM[r['Product_ID']]['Official_Product_Name']=='Regular Checking Account' for r in claims if r['Phase']=='P4' and r['Original_Record_ID']=='P4C-001812'),'PHP25000vsPHP10000isproductscope,notoneconflictingminimum')
check('LANDBANK minima remain tenor specific',any(r.get('Tenor')=='2_YEARS' and r['Numeric_Value']==2000 and r['Currency']=='USD' for r in claims if r['Phase']=='P6') and any(r.get('Tenor')=='3_YEARS' and r['Numeric_Value']==10000 and r['Currency']=='USD' for r in claims if r['Phase']=='P6'),'No universal amount selected from different placement brackets')
check('Duplicates reference retained canonical rows',all(r['Duplicate_Of'] in {x['Record_ID'] for x in claims if not x['Duplicate_Of']} for r in claims if r['Duplicate_Of']),'No deletion or chained duplicate references')
cm={r['Record_ID']:r for r in claims}
check('Duplicatefinancialcontexts identical',all(all(r.get(k)==cm[r['Duplicate_Of']].get(k) for k in ['Record_Scope','Temporal_Status','Value_State','Channel','Client','Customer_Type','Rail','Source_AsOf','Promo_Start','Tenor','Balance_From','Balance_To','Tier_Application']) for r in claims if r['Duplicate_Of']),'Different customer/channel/temporal scopes are not collapsed as duplicate values')
unique=[r for r in claims if not r['Duplicate_Of']]
views=['Source_Verified','Historical','Unverified','Not_Applicable','Not_Disclosed','Conflicting']
check('Status views exactly partition unique claims',sum(len(rd(C/(v+'.json'))) for v in views)==len(unique) and len({r['Record_ID'] for v in views for r in rd(C/(v+'.json'))})==len(unique),'No dropped/unclassified claims')
check('Sourceverified excludes conflicts/history/duplicates',all(r['Value_State']=='VERIFIED' and not r['Duplicate_Of'] for r in rd(C/'Source_Verified.json')),'Research disclosure view, not offer guarantee')
check('Sourceverified has no failed primarycapture',all(SM[r['Source_Key']]['HTTP_Status'] in [None,200] for r in rd(C/'Source_Verified.json')),'Partial browser captures explicitly identified')
aud=rd(C/'Transformation_Audit.json')
check('Every claim finalized in transformation audit',{r['Record_ID'] for r in claims}<={a['Record_ID'] for a in aud if a['Output_Table']=='Finalized_Claims'},'Includes final scope, status, duplicates and conflicts')
# Independently compare original imported raw values to the workbook source.
w=load_workbook(ROOT/'datasets/E_Services & products.xlsx',read_only=True,data_only=True)
for title,col,attr in [('Interest Rates','Published Interest Rate','INTEREST_RATE'),('Fees and Balances','Fee Amount / Schedule','FEE')]:
 rows=list(w[title].values);head=list(rows[0]);idcol='Unique Rate ID' if title=='Interest Rates' else 'Unique Fee ID'
 original={dict(zip(head,r))[idcol]:dict(zip(head,r))[col] for r in rows[1:]}
 check('Original values preserved: '+title,all(r['Raw_Value']==original[r['Original_Record_ID']] for r in claims if r['Phase']=='BASE' and r['Original_Record_ID'] in original and r['Attribute']==attr),'Exact original scalar/text values retained')
w.close()
# All exact source archives are checked. Citation-only entries legitimately have no local original.
bad=[];checked=0
for s in sources:
 if not s['Archive_File'] or not s['Archive_SHA256']:continue
 p=ROOT/s['Archive_File']
 if not p.is_file() or sha(p)!=s['Archive_SHA256']:bad.append(s['Source_Key'])
 checked+=1
check('Archived source byte hashes',not bad,f'{checked} source entries checked; mismatches:'+str(bad[:8]))
# Check every prior Phase2–5 file, not only five selected workbooks.
baseline=rd(OUT/'INPUT_BASELINE.json')
def integrity(item):
 file,old=item;p=ROOT/file;h=sha(p) if p.is_file() else None
 return {'File':file,'Before_SHA256':old['SHA256'],'After_SHA256':h,'Before_Bytes':old['Bytes'],'After_Bytes':p.stat().st_size if p.is_file() else None,'Result':'UNCHANGED' if h==old['SHA256'] else 'CHANGED_OR_MISSING'}
print('Verifying prior input baseline:',len(baseline),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:integrity_rows=list(pool.map(integrity,baseline.items()))
dump(OUT/'INPUT_INTEGRITY_RESULTS.json',integrity_rows)
check('All prior inputs preserved',all(r['Result']=='UNCHANGED' for r in integrity_rows),f'{len(integrity_rows)} input files hashed')
check('Originalworkbookbackup verified',sha(ROOT/'datasets/06_Backup'/TAG/'E_Services & products_ORIGINAL.xlsx')==sha(ROOT/'datasets/E_Services & products.xlsx'),'Byte-identical protected source copy')
# UTF8CSV round-trip, including exact header/row counts and absence of a UTF8BOM.
csv.field_size_limit(20_000_000);csvbad=[];csvcount=0
for p in sorted(C.glob('*.csv')):
 data=p.read_bytes()
 if data.startswith(b'\xef\xbb\xbf'):csvbad.append(p.name+':BOM')
 data.decode('utf-8',errors='strict')
 rows=rd(p.with_suffix('.json'))
 with p.open(encoding='utf-8',newline='') as f:
  reader=csv.DictReader(f);actual=list(reader)
 if len(actual)!=len(rows):csvbad.append(p.name+':rowcount')
 for i,r in enumerate(rows):
  for k,v in r.items():
   expected='' if v is None else str(v)
   if isinstance(v,(list,dict)):expected=json.dumps(v,ensure_ascii=False,sort_keys=True)
   if actual[i].get(k)!=expected:csvbad.append(p.name+f':row{i+2}:{k}');break
 csvcount+=1
check('UTF8CSVcomplete round-trip',not csvbad,f'{csvcount} CSVfiles; '+str(csvbad[:8]))
xf=OUT/'PHASE_06_CLEANED_DATA.xlsx'
with zipfile.ZipFile(xf) as z:check('WorkbookZIPCRC',z.testzip() is None,'All XLSXmembersreadable')
w=load_workbook(xf,read_only=True,data_only=False)
counts=rd(OUT/'RECORD_COUNTS.json')
check('All workbook tables present',set(counts)<=set(w.sheetnames),'Every normalized/raw/audit view')
parts=defaultdict(list)
for r in rd(C/'Long_Text.json'):parts[r['Long_Text_ID']].append((r['Part'],r['Text']))
full={k:''.join(v for _,v in sorted(vs)) for k,vs in parts.items()}
loss=[];formulas=0
for title,count in counts.items():
 expected=rd(C/(title+'.json'));ws=w[title]
 if ws.max_row!=len(expected)+1:loss.append((title,'rowcount'));continue
 rows=iter(ws);head=[c.value for c in next(rows)]
 for i,(actual,r) in enumerate(zip(rows,expected),2):
  for cell,k in zip(actual,head):
   formulas+=cell.data_type=='f'
   val=cell.value;val=full.get(val,val) if isinstance(val,str) else val
   ex=r.get(k)
   if isinstance(ex,(dict,list,tuple)):ex=json.dumps(ex,ensure_ascii=False,sort_keys=True)
   if ex=='':ex=None
   if val!=ex:loss.append((title,i,k))
w.close()
check('Every Excelcell matches normalized JSON',not loss,'No lost values, Unicode corruption or truncation; '+str(loss[:8]))
check('Workbook has no executable formulas',formulas==0,'All source strings literal')
dump(OUT/'VALIDATION_RESULTS.json',tests)
with (OUT/'VALIDATION_RESULTS.csv').open('w',encoding='utf-8',newline='') as f:
 cw=csv.DictWriter(f,fieldnames=['Test','Result','Detail'],lineterminator='\n');cw.writeheader();cw.writerows(tests)
print(json.dumps({'Checks':len(tests),'Failures':[r for r in tests if r['Result']!='PASS']},indent=2),flush=True)
assert all(r['Result']=='PASS' for r in tests), 'Phase6validationfailed; seeactualresults'
# Attach the actual validation results after read-back validation.
w=load_workbook(xf)
if 'Validation_Results' in w.sheetnames:del w['Validation_Results']
ws=w.create_sheet('Validation_Results');ws.append(['Test','Result','Detail'])
for r in tests:ws.append([r['Test'],r['Result'],r['Detail']])
for c in ws[1]:c.font=Font(bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='17365D')
ws.column_dimensions['A'].width=60;ws.column_dimensions['B'].width=12;ws.column_dimensions['C'].width=110
ws.freeze_panes='A2';ws.auto_filter.ref=ws.dimensions
w.save(xf);w.close()
with zipfile.ZipFile(xf) as z:assert z.testzip() is None

