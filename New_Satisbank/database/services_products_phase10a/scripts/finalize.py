"""Final read-only preservation and artifact inventory for Phase 10A."""
import csv,datetime,hashlib,json,sys
from pathlib import Path
APP=Path(__file__).resolve().parents[3];OUT=APP/'database/services_products_phase10a'
sys.path.insert(0,str(APP/'database/services_products_phase09/scripts'))
from common import connect,readonly,fingerprint,sha,write
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def main():
 b=read(OUT/'validation/BASELINE.json')
 changed=[n for n,h in b['files'].items() if not (APP/n).is_file() or sha(APP/n)!=h]
 if changed:raise RuntimeError('Preserved file mismatch; do not finalize')
 with connect() as c:readonly(c);actual=fingerprint(c);c.rollback()
 if actual!=b['objects']:raise RuntimeError('Live database differs; do not finalize')
 extra=[]
 for p in APP.rglob('*'):
  if not p.is_file() or OUT in p.parents or any(v in p.parts for v in ['.git','__pycache__','.venv','venv','node_modules']):continue
  n=p.relative_to(APP).as_posix()
  if n not in b['files']:extra.append(n)
 if any(not Path(n).name.startswith('~$') for n in extra):raise RuntimeError('Unexpected added file outside Phase10A')
 required=read(OUT/'validation/REQUIRED_DELIVERABLES.json')
 names=required['Original17']+required['ContinuationExtra']
 for n in names:
  if n=='ARTIFACT_CHECKSUMS.json':continue
  if not (OUT/n).is_file() or not (OUT/n).stat().st_size:raise RuntimeError('Required deliverable missing: '+n)
 excel=json.loads((OUT/'validation/NATIVE_EXCEL_OPEN_RESULTS.json').read_text(encoding='utf-8-sig'))
 if len(excel)!=11 or not all(x['Result']=='PASS' and x['ReadOnly'] and not x['SavedByValidation'] for x in excel):raise RuntimeError('Native Excel validation incomplete')
 forbidden=[p.relative_to(OUT).as_posix() for p in OUT.rglob('*') if p.is_file() and (p.name=='.env' or p.suffix.lower() in {'.dpapi','.dump'} or '.local-backups' in p.parts)]
 if forbidden:raise RuntimeError('Protected artifact in review output')
 write(OUT/'validation/FINAL_PRESERVATION.json',{'checked_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'original_files_checked':len(b['files']),'changed_original_files':changed,'extra_outside_phase10a':extra,'transient_external_files_preserved':True,'objects':actual,'accepted_phase10_exact_match':True,'backup_sha256_unchanged':sha(APP/b['backup'])==b['backup_sha256'],'live_dml_ddl':False,'application_changed':False,'mode_activated':False,'next_stage_started':False})
 write(OUT/'validation/FINAL_DELIVERABLE_CHECK.json',{'RequiredOriginal17':17,'ContinuationExtra':1,'all_required_present':True,'workbooks':11,'corresponding_clean_csvs':len(list((OUT/'csv').glob('*.csv'))),'native_excel_opens':11,'source_entries':len(read(OUT/'evidence/SOURCE_RESULTS.json')),'protected_artifacts':forbidden,'live_writes':False,'mode_activated':False})
 items=[]
 for p in sorted(OUT.rglob('*')):
  if not p.is_file() or p.name in {'ARTIFACT_CHECKSUMS.json','FILE_INVENTORY.csv'} or '__pycache__' in p.parts:continue
  items.append({'Relative Path':p.relative_to(OUT).as_posix(),'Bytes':p.stat().st_size,'SHA256':sha(p),'Scope':'New Phase10A review/preparation artifact only'})
 with (OUT/'FILE_INVENTORY.csv').open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=['Relative Path','Bytes','SHA256','Scope'],lineterminator='\n');w.writeheader();w.writerows(items)
 write(OUT/'ARTIFACT_CHECKSUMS.json',{'scope':'Phase10A files except self/inventory recursive hash. Reused archived inputs stay in prior phases and are pinned by the baseline and evidence source registry.','files':{r['Relative Path']:r['SHA256'] for r in items},'inventory_sha256':sha(OUT/'FILE_INVENTORY.csv')})
 manifest=read(OUT/'ARTIFACT_CHECKSUMS.json')
 if not all(sha(OUT/n)==h for n,h in manifest['files'].items()):raise RuntimeError('Artifact readback mismatch')
 if not all((OUT/n).is_file() for n in names):raise RuntimeError('Required inventory incomplete')
 print(json.dumps({'PreservedFiles':len(b['files']),'FileChanges':len(changed),'InventoriedArtifacts':len(items),'OriginalRequiredDeliverables':17,'ContinuationExtra':1,'LiveChanged':False,'ModesActivated':False,'ChecksumReadback':'PASS'}))
if __name__=='__main__':main()
