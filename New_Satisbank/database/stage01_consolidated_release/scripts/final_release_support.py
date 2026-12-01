"""Stage 1 protected checkpoints and maintenance controls; no live writes on import."""
import contextlib,datetime,json,re,zlib
from graphlib import TopologicalSorter
from uuid import uuid4
from stage1_common import *
ROOT=OUT/'final_review';VALIDATION=ROOT/'validation'
MUTABLE={'sb_bank_identities','sb_stage_products','sb_sp_product_versions','sb_source_files','sb_source_evidence','sb_operational_banks','sb_operational_profiles','sb_operational_products','sb_operational_services','sb_operational_rates'}
ACCOUNT_TABLES={'users','user_preferences','sb_saved_banks','sb_saved_comparisons'}
LOCKS=('satisbank_sp9_import','satisbank_stage1_release')

def stamp():return datetime.datetime.now(datetime.timezone.utc).isoformat()

def protect(value,label):
 raw=json.dumps(value,ensure_ascii=False,default=str).encode();packed=zlib.compress(raw);sealed=crypt(packed)
 if crypt(sealed,True)!=packed:raise RuntimeError('Protected artifact roundtrip failed')
 PRIVATE.mkdir(parents=True,exist_ok=True);path=PRIVATE/(label+'_'+uuid4().hex+'.dpapi')
 with path.open('xb') as f:f.write(sealed)
 return {'protected_path':path.relative_to(APP).as_posix(),'sha256':sha(path)}

def unprotect(reference):
 p=(APP/reference['protected_path']).resolve()
 if not p.is_relative_to(PRIVATE.resolve()) or sha(p)!=reference['sha256']:raise RuntimeError('Protected artifact identity mismatch')
 return json.loads(zlib.decompress(crypt(p.read_bytes(),True)))

def fresh_checkpoint():
 with connect() as c:
  readonly(c);actual=fingerprint(c);objects=kinds(c)
  graph={n:set() for n,k in objects.items() if k=='BASE TABLE'}
  for child,parent in query(c,'SELECT DISTINCT table_name,referenced_table_name FROM information_schema.key_column_usage WHERE table_schema=DATABASE() AND referenced_table_name IS NOT NULL'):graph[child].add(parent)
  for t,col in [('triggers','trigger_schema'),('routines','routine_schema'),('events','event_schema')]:
   if scalar(c,'SELECT COUNT(*) FROM information_schema.'+t+' WHERE '+col+'=DATABASE()'):raise RuntimeError('Unsupported supplementary schema objects')
  statements=[]
  for n in TopologicalSorter(graph).static_order():
   statements.append(ddl(c,n))
   with c.cursor() as q:
    q.execute('SELECT * FROM '+quote(n));cols=','.join(quote(x[0]) for x in q.description)
    while batch:=q.fetchmany(100):statements.append('INSERT INTO '+quote(n)+' ('+cols+') VALUES '+','.join('('+','.join(literal(v) for v in row)+')' for row in batch))
  views={n:ddl(c,n) for n,k in objects.items() if k=='VIEW'}
  graph={n:{v for v in views if v!=n and quote(v) in sql} for n,sql in views.items()}
  statements.extend(views[n] for n in TopologicalSorter(graph).static_order())
  if actual!=fingerprint(c):raise RuntimeError('Checkpoint snapshot changed')
  c.rollback()
 reference=protect({'sql':statements,'fingerprint':actual},'final_review_checkpoint')
 result={'captured_utc':stamp(),'database':LIVE,'objects':actual,'checkpoint':reference,'live_writes':False}
 path=VALIDATION/('CHECKPOINT_'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'_'+uuid4().hex[:8]+'.json');write(path,result)
 return path

@contextlib.contextmanager
def restored_checkpoint(path):
 base=read(path);snapshot=unprotect(base['checkpoint'])
 if snapshot['fingerprint']!=base['objects']:raise RuntimeError('Checkpoint content mismatch')
 name=PREFIX+uuid4().hex
 with connect(False) as server,server.cursor() as admin:
  admin.execute('CREATE DATABASE '+quote(name)+' CHARACTER SET utf8mb4 COLLATE utf8mb4_bin')
  try:
   with connect(name) as c,c.cursor() as q:
    for sql in snapshot['sql']:q.execute(sql)
    c.commit()
    if fingerprint(c)!=base['objects']:raise RuntimeError('Restored checkpoint differs')
   yield name
  finally:
   if not re.fullmatch(PREFIX+r'[0-9a-f]{32}',name):raise RuntimeError('Unsafe restore cleanup')
   admin.execute('DROP DATABASE '+quote(name))

@contextlib.contextmanager
def release_locks(c):
 c.rollback();owned=[]
 try:
  for name in LOCKS:
   if scalar(c,'SELECT GET_LOCK(%s,5)',(name,))!=1:raise RuntimeError('Release/import lock unavailable')
   owned.append(name)
   if scalar(c,'SELECT IS_USED_LOCK(%s)',(name,))!=scalar(c,'SELECT CONNECTION_ID()'):raise RuntimeError('Lock ownership mismatch')
  yield
 finally:
  c.rollback()
  for name in reversed(owned):query(c,'SELECT RELEASE_LOCK(%s)',(name,))

@contextlib.contextmanager
def application_read_barrier(target):
 guard=connect(target)
 protected=sorted(n for n,k in query(guard,'SHOW FULL TABLES') if k=='BASE TABLE' and n not in MUTABLE)
 if not ACCOUNT_TABLES<=set(protected):guard.close();raise RuntimeError('Account table not protected')
 try:
  with guard.cursor() as q:
   q.execute('SET SESSION lock_wait_timeout=5')
   q.execute('LOCK TABLES '+','.join(quote(n)+' READ' for n in protected))
  yield {'protected_tables':protected,'connection_id':scalar(guard,'SELECT CONNECTION_ID()')}
 finally:
  try:
   with guard.cursor() as q:q.execute('UNLOCK TABLES')
  finally:guard.close()

# Reuse the previously tested process suspension and FK auditor, not its old table barrier.
from deployment_support import paused_application_processes,all_foreign_keys
