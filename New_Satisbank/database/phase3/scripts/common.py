"""Shared Phase 3 utilities. Reuses the app DB configuration; never prints credentials."""
from pathlib import Path
import csv,hashlib,json,sys,re,datetime,decimal
HERE=Path(__file__).resolve().parents[1]
APP=HERE.parents[1]
sys.path.insert(0,str(APP))
import mysql.connector
from app import DB_CONFIG
BASELINE=HERE/'validation/phase3_integrity_baseline.json'
BACKUP=APP/'.local-backups/phase3/pre_phase3_backup.sql'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def connection(database=None):
 config=dict(DB_CONFIG)
 if database is False:config.pop('database',None)
 elif database:config['database']=database
 return mysql.connector.connect(**config)
def write_json(path,value):
 path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value,indent=2,default=str),encoding='utf-8')
def write_csv(path,rows,fields=None):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(rows[0]));w.writeheader();w.writerows(rows)
def quote(name):return '`'+name.replace('`','``')+'`'
def fingerprint(conn,tables=None):
 cur=conn.cursor()
 try:
  if tables is None:cur.execute('SHOW TABLES');tables=sorted(r[0] for r in cur.fetchall())
  result={}
  for name in tables:
   cur.execute('SHOW CREATE TABLE '+quote(name));ddl=cur.fetchone()[1]
   cur.execute('SELECT * FROM '+quote(name));rows=sorted(json.dumps(r,default=str,ensure_ascii=True) for r in cur.fetchall())
   result[name]={'records':len(rows),'schema_sha256':hashlib.sha256(ddl.encode()).hexdigest(),'records_sha256':hashlib.sha256('\n'.join(rows).encode()).hexdigest()}
  return result
 finally:cur.close()
def existing_files():
 # Snapshot pre-existing dataset and application files; newly created database artifacts are excluded.
 return {p.relative_to(APP).as_posix():sha(p) for p in sorted(APP.rglob('*')) if p.is_file() and HERE not in p.parents and not any(x in p.parts for x in ['__pycache__','.local-backups','.git'])}
def statements(sql):
 # Our generated DDL has no procedures/delimiters. Respect quotes and line comments.
 sql=re.sub(r'^\s*--.*$','',sql,flags=re.M);buf='';quoted=None;escape=False
 for c in sql:
  if escape:buf+=c;escape=False;continue
  if c=='\\' and quoted:buf+=c;escape=True;continue
  if quoted:
   buf+=c
   if c==quoted:quoted=None
  elif c in "'\"`":quoted=c;buf+=c
  elif c==';':
   if buf.strip():yield buf.strip()
   buf=''
  else:buf+=c
 if buf.strip():yield buf.strip()
def execute_sql(conn,path):
 cur=conn.cursor()
 try:
  for stmt in statements(path.read_text(encoding='utf-8')):cur.execute(stmt)
 finally:cur.close()
def literal(value):
 if value is None:return 'NULL'
 if isinstance(value,(int,float,decimal.Decimal)):return str(value)
 if isinstance(value,bytes):return "X'"+value.hex()+"'"
 return "CONVERT(X'"+str(value).encode('utf-8').hex()+"' USING utf8mb4)"
def make_baseline_backup():
 if BASELINE.exists() or BACKUP.exists():raise RuntimeError('Baseline/backup already exists; preserve it, do not overwrite')
 conn=connection();cur=conn.cursor()
 try:
  cur.execute('SHOW TABLES');tables=sorted(r[0] for r in cur.fetchall())
  if tables!=['user_preferences','users']:raise RuntimeError('Unexpected initial tables; review before baseline')
  conn.start_transaction(consistent_snapshot=True)
  original=fingerprint(conn)
  if original['users']['records']!=5 or original['user_preferences']['records']!=1:raise RuntimeError('Existing counts differ from approval; review actual state')
  sql=['-- Confidential local pre-Phase-3 backup. No credentials embedded.','SET NAMES utf8mb4;']
  for name in ['users','user_preferences']:
   cur.execute('SHOW CREATE TABLE '+quote(name));sql.append(cur.fetchone()[1]+';')
   cur.execute('SELECT * FROM '+quote(name));rows=cur.fetchall();cols=[d[0] for d in cur.description]
   for row in rows:sql.append('INSERT INTO '+quote(name)+' ('+','.join(quote(c) for c in cols)+') VALUES ('+','.join(literal(v) for v in row)+');')
  conn.rollback()
  BACKUP.parent.mkdir(parents=True,exist_ok=True);BACKUP.write_text('\n\n'.join(sql)+'\n',encoding='utf-8')
  write_json(BASELINE,{'snapshot_date':'2026-11-27','database_name':DB_CONFIG['database'],'existing_tables':original,'existing_files':existing_files(),'backup_file':str(BACKUP.relative_to(APP)),'backup_sha256':sha(BACKUP)})
 finally:cur.close();conn.close()
 print('Protected SQL backup and separate Phase 3 integrity baseline created; record details withheld.')
if __name__=='__main__':make_baseline_backup()
