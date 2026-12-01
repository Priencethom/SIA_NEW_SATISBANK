"""Stage1 helpers and fresh DPAPI checkpoint. No live data mutations."""
import contextlib,datetime,hashlib,json,re,sys,zlib
from graphlib import TopologicalSorter
from pathlib import Path
from uuid import uuid4
APP=Path(__file__).resolve().parents[3];OUT=APP/'database/stage01_consolidated_release';A=APP/'database/services_products_phase10a'
sys.path.insert(0,str(APP/'database/services_products_phase09/scripts'))
from common import connect as legacy_connect,config,readonly,fingerprint,query,scalar,ddl,literal,quote,kinds,crypt,sha,write,LIVE
PRIVATE=APP/'.local-backups/stage1_controlled_release';PREFIX='satisbank_s1_test_'
def connect(database=LIVE):
 if database is False or database==LIVE:return legacy_connect(database)
 if not re.fullmatch(PREFIX+r'[0-9a-f]{32}',str(database)):raise ValueError('Unapproved Stage1 database target')
 import mysql.connector
 cfg=config();cfg['database']=database
 return mysql.connector.connect(**cfg)
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def jhash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,ensure_ascii=True,default=str,separators=(',',':')).encode()).hexdigest()
def capture():
 path=OUT/'validation/BASELINE.json'
 if path.exists():
  print('Existing Stage1 checkpoint retained.');return
 expected=read(A/'validation/FINAL_PRESERVATION.json')['objects']
 with connect() as c:
  readonly(c);actual=fingerprint(c)
  differences=[n for n in actual if actual[n]!=expected.get(n)]
  if set(differences)-{'users','user_preferences','sb_saved_banks','sb_saved_comparisons'}:raise RuntimeError('Material non-account baseline difference')
  objects=kinds(c);graph={n:set() for n,k in objects.items() if k=='BASE TABLE'}
  for child,parent in query(c,'SELECT DISTINCT table_name,referenced_table_name FROM information_schema.key_column_usage WHERE table_schema=DATABASE() AND referenced_table_name IS NOT NULL'):graph[child].add(parent)
  for table,column in [('triggers','trigger_schema'),('routines','routine_schema'),('events','event_schema')]:
   if scalar(c,'SELECT COUNT(*) FROM information_schema.'+table+' WHERE '+column+'=DATABASE()'):raise RuntimeError('Unsupported extra objects')
  statements=[];schemas={}
  for n in TopologicalSorter(graph).static_order():
   definition=ddl(c,n);schemas[n]=definition;statements.append(definition)
   with c.cursor() as q:
    q.execute('SELECT * FROM '+quote(n));cols=','.join(quote(col[0]) for col in q.description)
    while batch:=q.fetchmany(100):statements.append('INSERT INTO '+quote(n)+' ('+cols+') VALUES '+','.join('('+','.join(literal(v) for v in row)+')' for row in batch))
  views={n:ddl(c,n) for n,k in objects.items() if k=='VIEW'}
  dependencies={n:{v for v in views if v!=n and quote(v) in definition} for n,definition in views.items()}
  for n in TopologicalSorter(dependencies).static_order():statements.append(views[n]);schemas[n]=views[n]
  if fingerprint(c)!=actual:raise RuntimeError('Inconsistent checkpoint')
  c.rollback()
 snapshot={'sql':statements,'schemas':schemas,'fingerprint':actual}
 encrypted=crypt(zlib.compress(json.dumps(snapshot,ensure_ascii=False,default=str).encode()))
 if json.loads(zlib.decompress(crypt(encrypted,True)))['fingerprint']!=actual:raise RuntimeError('Protected checkpoint verification failed')
 PRIVATE.mkdir(parents=True,exist_ok=True);backup=PRIVATE/('pre_stage1_'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'_'+uuid4().hex[:8]+'.dpapi')
 with backup.open('xb') as f:f.write(encrypted)
 pins=read(OUT/'validation/INPUT_FILE_PINS.json')
 write(path,{'captured_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'objects':actual,'accepted_phase10a_differences_preserved':differences,'backup':backup.relative_to(APP).as_posix(),'backup_sha256':sha(backup),'files':pins,'live_dml_ddl':False})
 print(json.dumps({'FreshProtectedCheckpoint':True,'Objects':len(actual),'ExistingFilesPinned':len(pins),'LiveWrites':False}))
def unpack():
 base=read(OUT/'validation/BASELINE.json');p=APP/base['backup']
 if sha(p)!=base['backup_sha256']:raise RuntimeError('Protected checkpoint hash mismatch')
 snapshot=json.loads(zlib.decompress(crypt(p.read_bytes(),True)))
 if snapshot['fingerprint']!=base['objects']:raise RuntimeError('Checkpoint baseline mismatch')
 return snapshot
@contextlib.contextmanager
def isolated():
 snapshot=unpack();name=PREFIX+uuid4().hex
 with connect(False) as server,server.cursor() as admin:
  admin.execute('CREATE DATABASE '+quote(name)+' CHARACTER SET utf8mb4 COLLATE utf8mb4_bin')
  try:
   with connect(name) as c,c.cursor() as q:
    for s in snapshot['sql']:q.execute(s)
    c.commit()
    if fingerprint(c)!=snapshot['fingerprint']:raise RuntimeError('Restored checkpoint mismatch')
   yield name
  finally:
   if not re.fullmatch(PREFIX+r'[0-9a-f]{32}',name):raise RuntimeError('Unsafe isolated cleanup')
   admin.execute('DROP DATABASE '+quote(name))
def test_guard(c):
 if not re.fullmatch(PREFIX+r'[0-9a-f]{32}',scalar(c,'SELECT DATABASE()')):raise PermissionError('No live release is enabled; record approvals and deployment authorization are required')
if __name__=='__main__':capture()
