"""Guarded, versioned schema apply/rollback. Never imports datasets."""
from common import *
import argparse
MIG=HERE/'migrations/V003_001__dataset_architecture.sql'
ROLL=HERE/'rollback/U003_001__dataset_architecture.sql'
INVENTORY=json.loads((HERE/'docs/schema_inventory.json').read_text())
VERSION=INVENTORY['version']
def base_objects(conn):
 c=conn.cursor();c.execute("SHOW FULL TABLES WHERE Table_type='BASE TABLE'");rows={r[0] for r in c.fetchall()};c.close();return rows
def apply(conn):
 objects=base_objects(conn);names={r['name'] for r in INVENTORY['tables']}
 if 'sb_schema_migrations' in objects:
  c=conn.cursor();c.execute('SELECT schema_sha256 FROM sb_schema_migrations WHERE version=%s',(VERSION,));row=c.fetchone();c.close()
  if row and row[0]==sha(MIG) and names.issubset(objects):return 'ALREADY_APPLIED'
  raise RuntimeError('Partial or conflicting Phase 3 schema; do not overwrite')
 if objects & names:raise RuntimeError('Name collision / partial schema; review before apply')
 execute_sql(conn,MIG)
 c=conn.cursor();c.execute('INSERT INTO sb_schema_migrations(version,schema_sha256) VALUES (%s,%s)',(VERSION,sha(MIG)));conn.commit();c.close()
 return 'APPLIED'
def rollback(conn):
 names={r['name'] for r in INVENTORY['tables']};objects=base_objects(conn)
 for name in names & objects:
  if name=='sb_schema_migrations':continue
  c=conn.cursor();c.execute('SELECT COUNT(*) FROM '+quote(name));count=c.fetchone()[0];c.close()
  if count:raise RuntimeError('Rollback refused: Phase 3 objects contain records; preserve data and plan forward migration')
 execute_sql(conn,ROLL);conn.commit();return 'ROLLED_BACK_EMPTY_SCHEMA'
def check_baseline(conn):
 baseline=json.loads(BASELINE.read_text())
 if sha(BACKUP)!=baseline['backup_sha256']:raise RuntimeError('Backup fingerprint changed')
 if fingerprint(conn,list(baseline['existing_tables']))!=baseline['existing_tables']:raise RuntimeError('Existing account/preferences/schema changed since baseline')
 for rel,value in baseline['existing_files'].items():
  if not (APP/rel).exists() or sha(APP/rel)!=value:raise RuntimeError('Pre-existing file changed: '+rel)
def validate_manifest():
 path=APP/'datasets/validation/data_quality_reports/cleaned_dataset_manifest.csv'
 with path.open(encoding='utf-8',newline='') as f:entries=list(csv.DictReader(f))
 ready=[Path(r['cleaned_file']).name for r in entries if r['readiness_status']=='READY FOR IMPORT']
 if sorted(ready)!=['service_aliases.csv','service_taxonomy.csv']:raise RuntimeError('Unexpected readiness manifest; review required')
 return sha(path)
def run_live(action):
 conn=connection()
 try:
  c=conn.cursor();c.execute('SELECT GET_LOCK(%s,0)',('satisbank_phase3_schema',));locked=c.fetchone()[0];c.close()
  if locked!=1:raise RuntimeError('Another migration holds the schema lock')
  check_baseline(conn);manifest_sha=validate_manifest()
  if action=='apply':
   results=json.loads((HERE/'validation/isolated_validation_results.json').read_text())
   if not results.get('passed') or results.get('migration_sha256')!=sha(MIG):raise RuntimeError('This exact SQL has not passed isolated tests')
   status=apply(conn)
  else:status=rollback(conn)
  check_baseline(conn)
  write_json(HERE/'validation'/('live_migration_result.json' if action=='apply' else 'live_rollback_result.json'),{'action':action,'status':status,'date':'2026-11-27','version':VERSION,'migration_sha256':sha(MIG),'backup_sha256':sha(BACKUP),'manifest_sha256':manifest_sha,'dataset_rows_imported':0,'existing_records_unchanged':True})
  print(status+'; existing records unchanged; zero dataset imports.')
 finally:
  c=conn.cursor();c.execute('SELECT RELEASE_LOCK(%s)',('satisbank_phase3_schema',));c.fetchone();c.close();conn.close()
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('action',choices=['apply','rollback']);run_live(parser.parse_args().action)
