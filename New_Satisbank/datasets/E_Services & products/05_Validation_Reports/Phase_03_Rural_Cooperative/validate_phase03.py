"""Independent saved-file validation and inventory; no network or application imports."""
import ast,csv,hashlib,json,zipfile
from pathlib import Path
import openpyxl
P=Path(__file__).resolve().parent;R=P.parents[2];TAG='Phase_03_Rural_Cooperative';C=R/'datasets/03_Cleaned_Data'/TAG
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
checks=[]
def check(k,ok,detail):checks.append({'Check':k,'Status':'PASS' if ok else 'FAIL','Details':detail})
summary=load(P/'RUN_SUMMARY.json');products=load(C/'product_catalog.json');claims=load(C/'claim_evidence.json');registry=load(C/'PRODUCT_ID_REGISTRY.json')
for rel,b in load(P/'INPUT_BASELINE.json').items():
 f=R/rel;check('Original input preserved '+rel,sha(f)==b['sha256'] and f.stat().st_size==b['bytes'],'Independent final hash comparison')
original=R/'datasets/E_Services & products.xlsx';backup=R/'datasets/06_Backup/Phase_01_Audit/E_Services & products_ORIGINAL_BACKUP.xlsx'
check('Original backup still exact',sha(original)==sha(backup),'No replacement or mutation of original workbook/backup')
check('Catalog count and stable IDs',len(products)==summary['products']==219 and len({p['Unique Product ID'] for p in products})==219,'219 distinct research records')
check('Excluded newsletter reserved, not recycled',registry.get('SB-017|ficonnect')=='PRD-0201' and 'PRD-0201' not in {p['Unique Product ID'] for p in products},'No identity/ID reassignment')
check('No duplicate bank/name keys',len({p['Registry Key'] for p in products})==len(products),'No responsive/new-run product duplication')
check('Every product has evidence',all(any(c['Product ID']==p['Unique Product ID'] and c['Field']=='Official Product Name' for c in claims) for p in products),'Named-product provenance retained')
check('All original source bytes retained',all(not s.get('File') or sha(R/s['File'])==s['SHA256'] for s in load(C/'source_register.json')),'Original HTML/PDF and error bytes still match')
check('No unlocated claims',all(c['Evidence Exact Excerpt'] and not c['Evidence Extraction'].startswith('DECLARED_SOURCE_LOCATOR') for c in claims),'All evidence excerpt methods resolved')
check('Missing five not invented',not any(p['Bank ID'] in ['SB-001','SB-003','SB-032','SB-037','SB-042'] for p in products),'No products from classification/directory inference')
check('Bank coverage and matrix',len(load(C/'bank_investigation_21.json'))==21 and len(load(C/'requirements_matrix_441.json'))==441,'All 20 core and one supplemental bank documented')
check('All issue IDs unique',len({x['Issue ID'] for x in load(C/'unresolved_issues.json')})==len(load(C/'unresolved_issues.json')),'Source errors and inquiry register not duplicated by finalizer')
check('Core checks all pass',summary['failures']==0 and all(c['Status']=='PASS' for c in load(P/'VALIDATION_RESULTS.json')),'30 saved core checks')
for script in P.glob('*.py'):
 ast.parse(script.read_text(encoding='utf-8'))
check('Offline scripts syntax',True,'All Phase 3 Python scripts parse')
xlsx=P/'PHASE_03_RURAL_COOPERATIVE_BANKS.xlsx'
with zipfile.ZipFile(xlsx) as z:check('Final XLSX CRC',z.testzip() is None,'No corrupted workbook members')
w=openpyxl.load_workbook(xlsx,read_only=True,data_only=False)
expected={'Product_Catalog':219,'Claim_Evidence':len(claims),'Product_Term_Variants':225,'Bank_Investigation_21':21,'Requirements_Matrix_441':441,'Validation_Checks':30,'ID_Registry':220}
check('Final workbook rows/sheets',len(w.sheetnames)==18 and all(w[k].max_row==n+1 for k,n in expected.items()),'All final data and validation records readable')
check('No executable spreadsheet formulas',not any(c.data_type=='f' for s in w for row in s for c in row),'Original strings remain literal')
w.close()
pairs=0;ok=True
for folder in [C,P,R/'datasets/04_Verified_Data'/TAG]:
 for j in folder.glob('*.json'):
  data=load(j);csvpath=j.with_suffix('.csv')
  if isinstance(data,list) and csvpath.exists() and csvpath.stat().st_size:
   with csvpath.open(encoding='utf-8-sig',newline='') as f:n=sum(1 for _ in csv.DictReader(f))
   pairs+=1;ok=ok and n==len(data)
check('JSON CSV reconciliation',ok,str(pairs)+' paired result files')
report=P/'PHASE_03_REPORT.md';text=report.read_text(encoding='utf-8') if report.exists() else ''
check('Report and every bank included',report.exists() and text.count('| SB-')==21,'Complete report with 21-bank table')
bda=next(p for p in products if p['Bank ID']=='SB-039' and p['Official Product Name']=='Basic Deposit Account')
check('BDA actual money fields',bda['Minimum Opening Deposit'].startswith('Initial Deposit') and 'P100.00' in bda['Minimum Opening Deposit'] and bda['Maintaining Balance'].startswith('Maintaining Balance'),'Document/ID text not misread as money')
fcdu=next(p for p in products if p['Bank ID']=='SB-028' and p['Official Product Name']=='FCDU Savings Deposit')
check('FCDU separate thresholds',fcdu['Minimum Opening Deposit']=='US$100.00','Distinct from US$200 ADB to earn interest')
check('Old checkpoint transcripts unchanged',all(sha(R/r['file'])==r['sha256'] for r in load(P/'NINE_FILE_CHECKPOINT_REVIEW.json') if r['file'].endswith('.txt')),'Seven valid research files reused byte-for-byte')
final={'Completed':'2026-11-29','Timezone':'Asia/Taipei','Passes':sum(x['Status']=='PASS' for x in checks),'Failures':sum(x['Status']=='FAIL' for x in checks),'Checks':checks}
(P/'FINAL_VALIDATION.json').write_text(json.dumps(final,indent=2),encoding='utf-8')
files=[]
for stage in ['01_Official_Sources','02_Raw_Extracted_Data','03_Cleaned_Data','04_Verified_Data','05_Validation_Reports']:
 for f in sorted((R/'datasets'/stage/TAG).rglob('*')):
  if f.is_file() and f.name not in ['FILE_INVENTORY.json','FILE_INVENTORY.csv']:
   files.append({'Path':f.relative_to(R).as_posix(),'Bytes':f.stat().st_size,'SHA256':sha(f)})
external=[{'Path':s['File'],'SHA256':s['SHA256'],'Role':'Unchanged Phase 2 source reused with original date'} for s in load(C/'source_register.json') if s['Source_ID'].startswith('PH2-')]
iv={'Artifact_Count_Excluding_Two_Inventory_Files':len(files),'Total_Bytes':sum(x['Bytes'] for x in files),'Files':files,'External_Unchanged_Source_References':external,'Inventory_Self_Hashes':'Excluded to avoid recursion'}
(P/'FILE_INVENTORY.json').write_text(json.dumps(iv,indent=2),encoding='utf-8')
with (P/'FILE_INVENTORY.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=['Path','Bytes','SHA256']);writer.writeheader();writer.writerows(files)
assert all(sha(R/x['Path'])==x['SHA256'] for x in files)
print(json.dumps({'final_passes':final['Passes'],'final_failures':final['Failures'],'core_passes':summary['passes'],'products':len(products),'claims':len(claims),'files':len(files),'xlsx_bytes':xlsx.stat().st_size},indent=2))
if final['Failures']:raise SystemExit('Independent final validation failed')
