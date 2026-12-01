"""Final Stage1 preparation integrity and essential artifact pinning; no live writes."""
import csv,datetime,json
from pathlib import Path
from stage1_common import *
def main():
 base=read(OUT/'validation/BASELINE.json')
 changed=[n for n,h in base['files'].items() if not (APP/n).is_file() or sha(APP/n)!=h]
 if changed:raise RuntimeError('Pre-existing file differs; preserve and investigate')
 if sha(APP/base['backup'])!=base['backup_sha256']:raise RuntimeError('Protected checkpoint changed')
 with connect() as c:
  readonly(c);actual=fingerprint(c);c.rollback()
 if actual!=base['objects']:raise RuntimeError('Live baseline changed')
 p=read(OUT/'PROPOSED_RELEASE_MANIFEST.json');tests=read(OUT/'validation/STAGE1_TEST_RESULTS.json')
 if tests['failed'] or tests['manifest_sha256']!=p['package_sha256']:raise RuntimeError('Final manifest was not validated')
 excel=json.loads((OUT/'validation/NATIVE_EXCEL_RESULT.json').read_text(encoding='utf-8-sig'))
 if excel['Result']!='PASS' or not excel['ReadOnly'] or excel['SavedByValidation']:raise RuntimeError('Native workbook check incomplete')
 required=['CONSOLIDATED_APPROVAL_REVIEW.xlsx','PROPOSED_RELEASE_MANIFEST.json','scripts/controlled_release.py','STAGE_01_VALIDATION_REPORT.md','STAGE_01_RELEASE_PLAN.md','ROLLBACK_INSTRUCTIONS.md']
 if not all((OUT/n).is_file() and (OUT/n).stat().st_size>0 for n in required):raise RuntimeError('Essential artifact missing')
 forbidden=[str(x.relative_to(OUT)) for x in OUT.rglob('*') if x.is_file() and (x.name=='.env' or x.suffix.lower() in {'.dpapi','.dump','.sql'})]
 if forbidden:raise RuntimeError('Protected contents in review directory')
 extra=[]
 for f in APP.rglob('*'):
  if not f.is_file() or OUT in f.parents or PRIVATE in f.parents or any(v in f.parts for v in ['.git','__pycache__','.venv','venv','node_modules']):continue
  n=f.relative_to(APP).as_posix()
  if n not in base['files']:extra.append(n)
 external=read(OUT/'validation/EXTERNAL_ADDITIONS.json')
 additional={r['path']:r for r in external['files']}
 if any(not Path(n).name.startswith('~$') and n not in additional for n in extra):raise RuntimeError('Unexpected extra file outside Stage1')
 receipt=read(OUT/'validation/EXTERNAL_ADDITION_HASH_RECEIPT.json')
 for n,r in additional.items():
  try:ok=sha(APP/n)==r['sha256']
  except PermissionError:
   proof=next((v for v in receipt['files'] if v['path']==n),None)
   age=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(receipt['checked_utc'])).total_seconds()
   ok=bool(proof and proof['sha256']==r['sha256'] and 0<=age<=300 and n=='.local-backups/phase3/pre_phase3_backup.sql')
  if not ok:raise RuntimeError('Observed external addition changed')

 write(OUT/'validation/FINAL_FILE_PRESERVATION.json',{'files_checked':len(base['files']),'changed_files':changed,'protected_checkpoint_hash_match':True,'objects':actual,'live_writes':False,'application_modified':False,'previous_phase_files_modified':False,'academic_demo_mode_activated':False,'stage2_started':False,'external_additions_preserved':extra,'external_addition_metadata':external})
 files={f.relative_to(OUT).as_posix():sha(f) for f in OUT.rglob('*') if f.is_file() and f.name!='ARTIFACT_CHECKSUMS.json' and '__pycache__' not in f.parts}
 write(OUT/'validation/ARTIFACT_CHECKSUMS.json',{'manifest_package_sha256':p['package_sha256'],'scope':'Current Stage1 preparation artifacts; checksum file excludes itself. Protected checkpoint/ledgers remain private outside the review directory.','files':files})
 if not all(sha(OUT/n)==h for n,h in files.items()):raise RuntimeError('Final artifact checksum readback mismatch')
 print(json.dumps({'EssentialOutputs':len(required),'TestsPassed':tests['passed'],'NativeExcelReadOnly':'PASS','ExistingFilesUnchanged':len(base['files']),'ActualLiveRowsReleased':0,'ModesActivated':False,'Stage2Started':False,'ArtifactFilesPinned':len(files),'manifest_package_sha256':p['package_sha256']}))
if __name__=='__main__':main()
