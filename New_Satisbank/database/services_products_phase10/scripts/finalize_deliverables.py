"""Finalize Phase 10 deliverable hashes and scope inventory, without live writes."""
import csv,hashlib,json,re,sys
from pathlib import Path
from evidence_audit import APP,OUT,read,write
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 required=read(OUT/'validation/REQUIRED_DELIVERABLES.json')
 if not all((OUT/r['File']).is_file() and (OUT/r['File']).stat().st_size>0 for r in required):raise RuntimeError('Required output missing')
 baseline=read(OUT/'validation/file_baseline.json')
 current={p.relative_to(APP).as_posix():p for p in APP.rglob('*') if p.is_file() and OUT not in p.parents and not any(v in p.parts for v in ['.git','__pycache__','.venv','venv','node_modules'])}
 changes=[n for n,h in baseline.items() if n not in current or digest(current[n])!=h]
 added=sorted(set(current)-set(baseline))
 if changes:raise RuntimeError('Existing project file changed')
 if any(not Path(n).name.startswith('~$') for n in added):raise RuntimeError('Unexpected added project file')
 # Existing Excel owner lock files are external transient artifacts; preserve them.
 forbidden=[]
 for p in OUT.rglob('*'):
  if p.is_file() and (p.suffix.lower() in {'.dpapi','.dump','.env'} or p.name=='.env' or '.local-backups' in p.parts):forbidden.append(p.relative_to(OUT).as_posix())
 if forbidden:raise RuntimeError('Protected artifact in review tree')
 prohibited={'password','password_hash','session_secret','db_password'}
 raw_bad=[]
 for p in (OUT/'raw').glob('*.json'):
  data=read(p)
  if isinstance(data,list):
   for r in data:
    if isinstance(r,dict) and prohibited.intersection(r):raw_bad.append(p.name)
 if raw_bad:raise RuntimeError('Private account columns in raw export')
 excel=json.loads((OUT/'validation/NATIVE_EXCEL_OPEN_RESULTS.json').read_text(encoding='utf-8-sig'))
 if len(excel)!=6 or not all(r['Result']=='PASS' and r['ReadOnly'] and not r['SavedByValidation'] for r in excel):raise RuntimeError('Native Excel check incomplete')
 write(OUT/'validation/FINAL_DELIVERABLE_REVIEW.json',{'required_files':len(required),'all_present':True,'native_excel_readonly_opens':6,'changed_original_files':changes,'files_pinned':len(baseline),'new_outside_phase10_transient_excel_owner_files':added,'transient_files_preserved':True,'prohibited_artifacts':forbidden,'raw_private_account_columns':raw_bad,'phase11_started':False,'live_writes':False})
 exclude={'FILE_INVENTORY.csv','ARTIFACT_CHECKSUMS.json'}
 rows=[]
 for p in sorted(OUT.rglob('*')):
  if not p.is_file() or p.name in exclude or '__pycache__' in p.parts:continue
  relative=p.relative_to(OUT).as_posix()
  rows.append({'Relative Path':relative,'Bytes':p.stat().st_size,'SHA256':digest(p),'Scope':'Phase 10 new review artifact only','Kind':'Isolated extraction dependency' if relative.startswith('tools/vendor/') else relative.split('/')[0] if '/' in relative else 'Required report/export or progress document'})
 with (OUT/'FILE_INVENTORY.csv').open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=['Relative Path','Bytes','SHA256','Scope','Kind'],lineterminator='\n');w.writeheader();w.writerows(rows)
 write(OUT/'ARTIFACT_CHECKSUMS.json',{'scope':'Phase 10 artifacts only; inventory/checksum files excluded from recursive self-hashing. Pre-existing project file pins remain in validation/file_baseline.json.','files':{r['Relative Path']:r['SHA256'] for r in rows},'inventory_sha256':digest(OUT/'FILE_INVENTORY.csv')})
 # Independently read the just-created inventory back and verify every referenced file.
 with (OUT/'FILE_INVENTORY.csv').open(encoding='utf-8',newline='') as f:
  checked=list(csv.DictReader(f))
 assert len(checked)==len(rows) and all(digest(OUT/r['Relative Path'])==r['SHA256'] and (OUT/r['Relative Path']).stat().st_size==int(r['Bytes']) for r in checked)
 print(json.dumps({'RequiredDeliverables':len(required),'InventoriedFiles':len(rows),'OriginalFilesChanged':len(changes),'Phase11Started':False,'HashReadback':'PASS'}))
if __name__=='__main__':main()
