"""Phase 10A preservation snapshot. All live SQL is SELECT in read-only transaction."""
import datetime,hashlib,json,sys
from pathlib import Path
APP=Path(__file__).resolve().parents[3];OUT=APP/'database/services_products_phase10a'
sys.path.insert(0,str(APP/'database/services_products_phase09/scripts'))
from common import connect,readonly,fingerprint,sha,write
def main():
 path=OUT/'validation/BASELINE.json'
 if path.exists():
  print('Existing Phase 10A baseline preserved.');return
 accepted=json.loads((APP/'database/services_products_phase10/validation/FINAL_INTEGRITY.json').read_text(encoding='utf-8'))
 with connect() as c:
  readonly(c);actual=fingerprint(c);c.rollback()
 if actual!=accepted['objects']:raise RuntimeError('Live database differs from accepted Phase 10')
 files={}
 for p in APP.rglob('*'):
  if not p.is_file() or OUT in p.parents or any(v in p.parts for v in ['.git','__pycache__','.venv','venv','node_modules']) or p.name.startswith('~$'):continue
  files[p.relative_to(APP).as_posix()]=sha(p)
 p10=json.loads((APP/'database/services_products_phase10/ARTIFACT_CHECKSUMS.json').read_text(encoding='utf-8'))
 for n,h in p10['files'].items():
  if sha(APP/'database/services_products_phase10'/n)!=h:raise RuntimeError('Accepted Phase 10 artifact changed: '+n)
 old=json.loads((APP/'database/services_products_phase10/validation/integrity_baseline.json').read_text(encoding='utf-8'))
 write(path,{'phase':'10A','captured_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'objects':actual,'files':files,'phase10_exact_match':True,'backup':old['backup'],'backup_sha256':old['backup_sha256'],'live_writes':False})
 write(OUT/'validation/integrity_baseline.json',{'objects':actual,'files':files,'backup':old['backup'],'backup_sha256':old['backup_sha256']})
 write(OUT/'validation/file_baseline.json',files)
 print(json.dumps({'Objects':len(actual),'FilesPinned':len(files),'AcceptedPhase10Exact':True,'LiveWrites':False}))
if __name__=='__main__':main()
