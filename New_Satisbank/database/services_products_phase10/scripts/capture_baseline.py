"""Phase 10 immutable-baseline capture and public staging export. Live connection is read-only."""
import concurrent.futures,datetime,hashlib,json,re,sys
from pathlib import Path
APP=Path(__file__).resolve().parents[3];OUT=APP/'database/services_products_phase10'
sys.path.insert(0,str(APP/'database/services_products_phase09/scripts'))
from common import connect,readonly,fingerprint,query,ddl,sha,write
TABLES=['sb_stage_products','sb_sp_product_versions','sb_stage_rates','sb_stage_fees','sb_stage_service_evidence','sb_stage_bank_evidence','sb_source_evidence','sb_source_files','sb_import_batches','sb_bank_identities','sb_service_categories','sb_sp_import_objects','sb_stage_records']
EXPECTED=dict(zip(TABLES[:7],[605,517,455,558,1615,251,1956]))
def capture():
 OUT.mkdir(parents=True,exist_ok=True)
 baseline=OUT/'validation/integrity_baseline.json'
 if baseline.exists():
  saved=json.loads(baseline.read_text(encoding='utf-8'))
  with connect() as c:readonly(c);actual=fingerprint(c);c.rollback()
  if actual!=saved['objects']:raise RuntimeError('Live state differs from Phase 10 baseline')
  print('Existing Phase 10 checkpoint verified; exports preserved.');return
 phase9=json.loads((APP/'database/services_products_phase09/deployment/FINAL_LIVE_VALIDATION.json').read_text(encoding='utf-8'))['objects']
 with connect() as c:
  readonly(c);actual=fingerprint(c)
  if actual!=phase9:raise RuntimeError('Live state differs materially from accepted Phase 9 deployment')
  if any(actual[n]['records']!=count for n,count in EXPECTED.items()):raise RuntimeError('Requested staging counts differ')
  public={}
  for name in TABLES:
   with c.cursor(dictionary=True) as q:q.execute('SELECT * FROM '+name);public[name]=q.fetchall()
  schemas={n:ddl(c,n) for n in actual if n.startswith('sb_operational_') or actual[n]['kind']=='VIEW'}
  c.rollback()
 paths=[p for p in APP.rglob('*') if p.is_file() and OUT not in p.parents and not any(s in p.parts for s in ['.git','__pycache__','.venv','venv','node_modules'])]
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:checksums=dict(pool.map(lambda p:(p.relative_to(APP).as_posix(),sha(p)),paths))
 write(baseline,{'phase':10,'captured_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'objects':actual,'files':checksums,'live_modification_authorized':False,'phase9_preserved':True})
 for name,rows in public.items():write(OUT/'raw'/(name+'.json'),rows)
 pattern='DEFINER='+chr(96)+'[^'+chr(96)+']*'+chr(96)+'@'+chr(96)+'[^'+chr(96)+']*'+chr(96)
 write(OUT/'raw/operational_schema_and_views.json',{n:re.sub(pattern,'DEFINER=[REDACTED]',s) for n,s in schemas.items()})
 write(OUT/'validation/baseline_reconciliation.json',{'phase9_exact_match':True,'staging_counts':EXPECTED,'protected_counts':{n:actual[n]['records'] for n in ['users','user_preferences','sb_saved_banks','sb_saved_comparisons','sb_bank_identities','sb_service_categories']},'operational_counts':{n:x['records'] for n,x in actual.items() if n.startswith('sb_operational_') or x['kind']=='VIEW'},'files_pinned':len(checksums)})
 print(json.dumps({'Phase9_Exact_Match':True,'Staging_Counts':EXPECTED,'Files_Pinned':len(checksums),'Live_Writes':False}))
if __name__=='__main__':capture()
