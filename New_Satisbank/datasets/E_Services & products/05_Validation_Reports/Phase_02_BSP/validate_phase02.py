"""Independent final artifact/readback checks; no app or DB initialization."""
import csv,hashlib,json,zipfile
from pathlib import Path
import openpyxl
P=Path(__file__).resolve().parent
R=P.parents[2]
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
result=[]
def check(name,ok,details):result.append(dict(Check=name,Status='PASS' if ok else 'FAIL',Details=details))
C=R/'datasets/03_Cleaned_Data/Phase_02_BSP';RAW=R/'datasets/02_Raw_Extracted_Data/Phase_02_BSP';S=R/'datasets/01_Official_Sources/Phase_02_BSP'
datasets={n:load(C/(n+'.json')) for n in ['bda_products','demand_regulatory_listings','transfer_fees','credit_card_undated_reference','phase1_gap_followup','canonical_bank_coverage']}
check('Final source populations',[len(datasets[n]) for n in datasets]==[172,159,444,468,343,49],'All source and canonical follow-up counts independently reloaded')
check('Original backup equal',sha(R/'datasets/E_Services & products.xlsx')==sha(R/'datasets/06_Backup/Phase_01_Audit/E_Services & products_ORIGINAL_BACKUP.xlsx'),'Existing Phase 1 original backup remains exact')
for rel,v in load(P/'INPUT_INTEGRITY_BASELINE.json').items():check('Final input unchanged '+rel,sha(R/rel)==v['sha256'] and (R/rel).stat().st_size==v['bytes'],'SHA256 and bytes equal before baseline')
for source in load(S/'DOWNLOAD_MANIFEST.json'):
 f=R/source['file']
 check('Archive digest '+source['source_id'],sha(f)==source['sha256'] and f.stat().st_size==source['bytes'],'Original downloaded bytes match manifest')
 if source['http_status']==200:check('PDF signature '+source['source_id'],f.read_bytes().startswith(b'%PDF-'),'Not an HTML denial response')
textfiles=[RAW/f'BSP_{tag}_page_{i}.txt' for tag,n in [('BDA',7),('DEMAND',3),('TRANSFER',4)] for i in range(1,n+1)]
check('All 14 PDF page text files',all(p.is_file() and p.stat().st_size>0 for p in textfiles),'Every page preserved')
for r in load(RAW/'source_evidence.json'):
 assert sha(R/r['Source_File'])==r['Source_SHA256'],r['Evidence_ID']
check('Evidence hashes resolve',True,'Every provenance reference resolves to the exact archived source/text file')
with zipfile.ZipFile(P/'PHASE_02_BSP_DATA.xlsx') as z:check('Final workbook CRC',z.testzip() is None,'Saved final archive read')
w=openpyxl.load_workbook(P/'PHASE_02_BSP_DATA.xlsx',read_only=True,data_only=False)
expect={'BDA_Products':172,'Demand_Regulatory':159,'Transfer_Fees':444,'Card_Undated_Reference':468,'Phase1_Gap_Followup_343':343,'Bank_Coverage_49':49,'Validation_Checks':33}
check('Final sheet and row counts',len(w.sheetnames)==21 and all(w[n].max_row==v+1 for n,v in expect.items()),'21 sheets; final growing validation log has all 33 checks')
check('Final literal source cells',not any(c.data_type=='f' for s in w for row in s for c in row),'No formula cells or hidden computational claims')
check('Final sheet usability',all(s.freeze_panes=='A2' and s.auto_filter.ref for s in openpyxl.load_workbook(P/'PHASE_02_BSP_DATA.xlsx')),'Filters and frozen headers')
w.close()
compare=[]
for folder in [C,RAW,P,R/'datasets/04_Verified_Data/Phase_02_BSP']:
 for j in folder.glob('*.json'):
  data=load(j);p=j.with_suffix('.csv')
  if isinstance(data,list) and p.exists() and p.stat().st_size:
   with p.open(encoding='utf-8-sig',newline='') as f:n=sum(1 for _ in csv.DictReader(f))
   compare.append((j.name,n,len(data)))
check('CSV JSON reconciliation',all(n==m for _,n,m in compare),str(len(compare))+' paired artifacts')
check('Report required content',(P/'PHASE_02_REPORT.md').is_file() and (P/'PHASE_02_REPORT.md').read_text(encoding='utf-8').count('| SB-')==49,'Narrative and complete 49-bank table present')
check('Core validation all pass',all(r['Status']=='PASS' for r in load(P/'VALIDATION_RESULTS.json')),'33 core checks; source exceptions remain documented, not test failures')
check('No cards in dated subset',not list((R/'datasets/04_Verified_Data/Phase_02_BSP').glob('*card*')),'Undated card facts held in cleaned only')
final={'completed_date':'2026-11-29','timezone':'Asia/Taipei','passes':sum(r['Status']=='PASS' for r in result),'failures':sum(r['Status']=='FAIL' for r in result),'checks':result}
(P/'FINAL_VALIDATION.json').write_text(json.dumps(final,indent=2),encoding='utf-8')
inventory=[]
for stage in ['01_Official_Sources','02_Raw_Extracted_Data','03_Cleaned_Data','04_Verified_Data','05_Validation_Reports']:
 folder=R/'datasets'/stage/'Phase_02_BSP'
 for f in sorted(folder.rglob('*')):
  if f.is_file() and f.name not in ['FILE_INVENTORY.json','FILE_INVENTORY.csv']:
   inventory.append(dict(Path=f.relative_to(R).as_posix(),Bytes=f.stat().st_size,SHA256=sha(f)))
iv={'count_excluding_inventory_files':len(inventory),'bytes_excluding_inventory_files':sum(r['Bytes'] for r in inventory),'excludes':'FILE_INVENTORY.json and FILE_INVENTORY.csv to avoid self-hash recursion','files':inventory}
(P/'FILE_INVENTORY.json').write_text(json.dumps(iv,indent=2),encoding='utf-8')
with (P/'FILE_INVENTORY.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=['Path','Bytes','SHA256']);writer.writeheader();writer.writerows(inventory)
assert all(sha(R/r['Path'])==r['SHA256'] for r in inventory),'Inventory readback failed'
print(json.dumps({k:final[k] for k in ['passes','failures']},indent=2))
print('Inventory:',len(inventory),'artifacts excluding 2 inventory files;',iv['bytes_excluding_inventory_files'],'bytes')
print('Workbook:',(P/'PHASE_02_BSP_DATA.xlsx').stat().st_size,'bytes')
if final['failures']:raise SystemExit('Final validation failed')
