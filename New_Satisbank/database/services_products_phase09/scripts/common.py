"""Local integration helpers. Credentials stay in memory; never import Flask at capture time."""
import ast,base64,collections,concurrent.futures,datetime,decimal,hashlib,json,os,re,subprocess,sys,zlib
from contextlib import contextmanager
from pathlib import Path
from graphlib import TopologicalSorter
from uuid import uuid4
import mysql.connector
APP=Path(__file__).resolve().parents[3]
OUT=APP/'database/services_products_phase09';VALIDATION=OUT/'validation'
PACKAGE=APP/'datasets/07_Final_Dataset/database_ready'
PRIVATE=APP/'.local-backups/services_products_phase09'
LIVE='satisbank_new';TEST_PREFIX='satisbank_sp9_test_'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf-8')
def quote(name):
 if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',name):raise ValueError('Unsafe SQL identifier')
 return chr(96)+name+chr(96)
def config():
 tree=ast.parse((APP/'app.py').read_text(encoding='utf-8-sig'))
 node=next(n.value for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='DB_CONFIG' for t in n.targets))
 def value(n):
  if isinstance(n,ast.Call) and ast.unparse(n.func)=='os.environ.get' and not n.keywords:
   return os.environ.get(*(ast.literal_eval(a) for a in n.args))
  return ast.literal_eval(n)
 if not isinstance(node,ast.Dict):raise RuntimeError('Unrecognized credential configuration shape')
 cfg={ast.literal_eval(k):value(v) for k,v in zip(node.keys,node.values)}
 if cfg.get('database')!=LIVE:raise RuntimeError('Unexpected live database identity')
 cfg.update(connection_timeout=8);return cfg
def connect(database=LIVE):
 cfg=config()
 if database is False:cfg.pop('database')
 elif database!=LIVE and not re.fullmatch(TEST_PREFIX+r'[0-9a-f]{32}',database):raise ValueError('Unapproved database target')
 else:cfg['database']=database
 return mysql.connector.connect(**cfg)
def query(c,sql,args=()):
 with c.cursor() as q:q.execute(sql,args);return q.fetchall()
def scalar(c,sql,args=()):return query(c,sql,args)[0][0]
def kinds(c):return dict(query(c,'SHOW FULL TABLES'))
def ddl(c,name):return query(c,'SHOW CREATE TABLE '+quote(name))[0][1].replace(quote(scalar(c,'SELECT DATABASE()'))+'.','')
def fingerprint(c):
 result={}
 for name,kind in sorted(kinds(c).items()):
  sql=ddl(c,name)
  values=query(c,'SELECT * FROM '+quote(name))
  serialized=sorted(json.dumps(r,ensure_ascii=True,default=str) for r in values)
  result[name]={'kind':kind,'records':len(values),'schema_sha256':hashlib.sha256(re.sub(r' AUTO_INCREMENT=\d+','',sql).encode()).hexdigest(),'records_sha256':hashlib.sha256('\n'.join(serialized).encode()).hexdigest()}
 return result
def readonly(c):
 c.rollback()
 with c.cursor() as q:q.execute('SET TRANSACTION READ ONLY');q.execute('START TRANSACTION WITH CONSISTENT SNAPSHOT')
def literal(v):
 if v is None:return 'NULL'
 if isinstance(v,bool):return '1' if v else '0'
 if isinstance(v,(int,float,decimal.Decimal)):return str(v)
 if isinstance(v,bytes):return "X'"+v.hex()+"'"
 return "CONVERT(X'"+str(v).encode().hex()+"' USING utf8mb4)"
def crypt(payload,decrypt=False):
 method='Unprotect' if decrypt else 'Protect'
 ps="Add-Type -AssemblyName System.Security; $ErrorActionPreference='Stop'; $b=New-Object IO.MemoryStream; [Console]::OpenStandardInput().CopyTo($b); $o=[Security.Cryptography.ProtectedData]::"+method+"($b.ToArray(),$null,[Security.Cryptography.DataProtectionScope]::CurrentUser); [Console]::OpenStandardOutput().Write($o,0,$o.Length)"
 p=subprocess.run(['powershell','-NoProfile','-NonInteractive','-Command',ps],input=payload,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 if p.returncode:raise RuntimeError('DPAPI operation failed; no plaintext was written')
 return p.stdout
def files():
 result={}
 for p in sorted(APP.rglob('*')):
  if not p.is_file() or OUT in p.parents or PRIVATE in p.parents:continue
  if any(x in p.parts for x in ['__pycache__','.git','.venv','venv','node_modules']):continue
  result[p.relative_to(APP).as_posix()]=sha(p)
 return result
def backup_paths():
 base=VALIDATION/'integrity_baseline.json'
 if base.exists():
  b=json.loads(base.read_text(encoding='utf-8'));return base,APP/b['backup']
 return base,PRIVATE/'pre_integration.dpapi'
def capture(refresh=False):
 base,backup=backup_paths()
 if refresh:
  label=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'_'+uuid4().hex[:8]
  base=VALIDATION/('pre_deployment_'+label+'.json');backup=PRIVATE/('pre_deployment_'+label+'.dpapi')
 if base.exists():
  unpack();print(json.dumps({'Capture':'EXISTING_VERIFIED_CHECKPOINT','Backup_SHA256':sha(backup)}));return
 if backup.exists():raise RuntimeError('Backup exists without baseline; preserve and investigate')
 OUT.mkdir(parents=True,exist_ok=True);VALIDATION.mkdir(parents=True,exist_ok=True);PRIVATE.mkdir(parents=True,exist_ok=True)
 with connect() as c:
  readonly(c)
  if scalar(c,'SELECT DATABASE()')!=LIVE:raise RuntimeError('Wrong database')
  objects=kinds(c);graph={n:set() for n,k in objects.items() if k=='BASE TABLE'}
  for child,parent in query(c,"SELECT DISTINCT table_name,referenced_table_name FROM information_schema.key_column_usage WHERE table_schema=DATABASE() AND referenced_table_name IS NOT NULL"):
   graph[child].add(parent)
  supplementary={t:scalar(c,'SELECT COUNT(*) FROM information_schema.'+t+' WHERE '+('trigger_schema' if t=='triggers' else 'routine_schema' if t=='routines' else 'event_schema')+'=DATABASE()') for t in ['triggers','routines','events']}
  if any(supplementary.values()):raise RuntimeError('Additional database objects need explicit backup support')
  sql=[];schemas={}
  for n in TopologicalSorter(graph).static_order():
   s=ddl(c,n);schemas[n]=s;sql.append(s)
   with c.cursor() as q:
    q.execute('SELECT * FROM '+quote(n));cols=','.join(quote(x[0]) for x in q.description)
    while rows:=q.fetchmany(100):
     sql.append('INSERT INTO '+quote(n)+' ('+cols+') VALUES '+','.join('('+','.join(literal(v) for v in r)+')' for r in rows))
  views={n:ddl(c,n) for n,k in objects.items() if k=='VIEW'}
  vg={n:{v for v in views if v!=n and quote(v) in s} for n,s in views.items()}
  for n in TopologicalSorter(vg).static_order():sql.append(views[n]);schemas[n]=views[n]
  state=fingerprint(c)
  metadata={'captured_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'version':scalar(c,'SELECT VERSION()'),'server_date':str(scalar(c,'SELECT CURRENT_DATE()')),'objects':state,'database':LIVE,'engines':query(c,"SELECT table_name,engine FROM information_schema.tables WHERE table_schema=DATABASE() AND table_type='BASE TABLE'"),'supplementary_objects':supplementary,'dependencies':{k:sorted(v) for k,v in graph.items()}}
  c.rollback()
 archive={'sql':sql,'fingerprint':state,'schemas':schemas,'captured_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 raw=json.dumps(archive,ensure_ascii=False,default=str).encode();encrypted=crypt(zlib.compress(raw))
 if crypt(encrypted,True)!=zlib.compress(raw):raise RuntimeError('Protected backup round trip failed')
 with backup.open('xb') as f:f.write(encrypted)
 metadata.update(backup=backup.relative_to(APP).as_posix(),backup_sha256=sha(backup),files=files(),capture_scope='Read-only consistent live snapshot; SQL and private records written only inside DPAPI CurrentUser archive')
 write(base,metadata)
 # No row values, plaintext dumps or credentials in review artifacts.
 write(VALIDATION/'live_schema_inventory.json',{'schemas':{k:v for k,v in schemas.items() if k not in {'users','user_preferences'}},'objects':state,'version':metadata['version']})
 print(json.dumps({'Capture':'COMPLETE','Version':metadata['version'],'Tables':sum(k=='BASE TABLE' for k in objects.values()),'Views':sum(k=='VIEW' for k in objects.values()),'Protected_Counts':{n:state[n]['records'] for n in ['users','user_preferences','sb_saved_banks','sb_bank_identities']},'Backup':metadata['backup'],'Backup_Verified':True}))
def unpack():
 base,backup=backup_paths();b=json.loads(base.read_text(encoding='utf-8'))
 if sha(backup)!=b['backup_sha256']:raise RuntimeError('Backup hash mismatch')
 obj=json.loads(zlib.decompress(crypt(backup.read_bytes(),True)))
 if obj['fingerprint']!=b['objects']:raise RuntimeError('Backup baseline mismatch')
 return obj
@contextmanager
def isolated():
 # Database creation/deletion is restricted to a fresh random test namespace, never LIVE.
 snapshot=unpack();name=TEST_PREFIX+uuid4().hex
 with connect(False) as server,server.cursor() as admin:
  admin.execute('CREATE DATABASE '+quote(name)+' CHARACTER SET utf8mb4 COLLATE utf8mb4_bin')
  try:
   with connect(name) as c,c.cursor() as q:
    for statement in snapshot['sql']:q.execute(statement)
    c.commit()
    if fingerprint(c)!=snapshot['fingerprint']:raise RuntimeError('Protected restore fingerprint mismatch')
   yield name
  finally:
   if not re.fullmatch(TEST_PREFIX+r'[0-9a-f]{32}',name):raise RuntimeError('Unsafe test cleanup')
   admin.execute('DROP DATABASE '+quote(name))
if __name__=='__main__':
 try:capture(refresh='--refresh' in sys.argv)
 except Exception as e:
  print(json.dumps({'Capture':'FAILED','Error_Type':type(e).__name__,'Database_Error_Code':getattr(e,'errno',None),'Message':'Protected checkpoint could not complete; no live writes attempted.'}));raise SystemExit(1)
