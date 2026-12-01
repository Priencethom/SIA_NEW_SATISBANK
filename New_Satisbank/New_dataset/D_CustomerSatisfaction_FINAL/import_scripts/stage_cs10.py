#!/usr/bin/env python3
"""Load only into a dedicated, isolated CS10 staging database. Never imports into the app database."""
import argparse, csv, hashlib, json, os, sqlite3, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SCHEMA=json.loads((ROOT/'database_mapping/staging_schema.json').read_text(encoding='utf8'))
def q(s):return '`'+s+'`'
def table(n):return q('cs10_'+n)
def ddl(spec,engine):
 parts=[q(f['name'])+' '+f['type']+(' NOT NULL' if not f['nullable'] else '') for f in spec['fields']]
 parts.append('PRIMARY KEY ('+', '.join(q(x) for x in spec['primary_key'])+')')
 parts.extend('FOREIGN KEY ('+q(c)+') REFERENCES '+table(t)+' ('+q(k)+')' for c,t,k in spec['foreign_keys'])
 return 'CREATE TABLE '+table(spec['name'])+' (\n  '+',\n  '.join(parts)+'\n)'+(' ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin' if engine=='mariadb' else '')
def read_data(spec):
 p=ROOT/spec['path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==spec['sha256'],f'Checksum mismatch: {p}'
 with p.open(encoding='utf8',newline='') as f:
  r=csv.DictReader(f);assert r.fieldnames==[x['name'] for x in spec['fields']]
  rows=[]
  for row in r:
   a=[]
   for col in spec['fields']:
    v=row[col['name']];a.append(None if v=='' else int(v) if col['kind']=='int' else float(v) if col['kind']=='float' else v)
   rows.append(tuple(a))
 assert len(rows)==spec['rows'];return rows
VIEWS={
 'cs10_demo_bank_profile':"SELECT s.bank_id,s.bank_name,s.bank_classification,s.average_overall_satisfaction,s.average_service_quality,s.average_trust_and_security,s.average_digital_banking,s.average_customer_loyalty,s.eligible_satisfaction_response_count,s.bank_ranking,s.review_count,s.data_origin,'Simulated customer data' AS display_label FROM cs10_bank_satisfaction_summary s WHERE s.data_origin='SYNTHETIC_DEMO'",
 'cs10_demo_rankings':"SELECT * FROM cs10_bank_rankings WHERE data_origin='SYNTHETIC_DEMO' AND eligible_responses>=5 AND recommendation_eligible=0",
 'cs10_official_context':"SELECT * FROM cs10_bsp_secondary_data WHERE data_origin='OFFICIAL_SECONDARY_AGGREGATE' AND bank_rating_eligible=0 AND recommendation_eligible=0",
 'cs10_demo_existing_satisfaction':"SELECT * FROM cs10_customer_satisfaction_metrics WHERE data_origin='SYNTHETIC_DEMO' AND client_status='Existing' AND eligible_satisfaction_response=1",
 'cs10_demo_reviews':"SELECT * FROM cs10_customer_reviews_synthetic WHERE data_origin='SYNTHETIC_DEMO'",
 'cs10_demo_preferences':"SELECT * FROM cs10_customer_banking_preferences WHERE data_origin='SYNTHETIC_DEMO'"
}
def empty_database(conn,engine):
 c=conn.cursor();c.execute("SELECT name FROM sqlite_master WHERE type IN ('table','view') AND name NOT LIKE 'sqlite_%'" if engine=='sqlite' else 'SHOW FULL TABLES');return not c.fetchall()
def stage(conn,engine):
 if not empty_database(conn,engine):raise RuntimeError('Refusing to load: staging database is not empty. Use a new empty dedicated database.')
 # validate hashes and row structure before any writes
 data=[(s,read_data(s)) for s in SCHEMA];cur=conn.cursor()
 for s,_ in data:cur.execute(ddl(s,engine))
 for n,sql in VIEWS.items():cur.execute('CREATE VIEW '+q(n)+' AS '+sql)
 conn.commit() # MariaDB DDL auto commits; schema is intentionally isolated
 try:
  cur.execute('BEGIN' if engine=='sqlite' else 'START TRANSACTION')
  for s,rows in data:
   columns=', '.join(q(x['name']) for x in s['fields']);placeholders=', '.join(['?' if engine=='sqlite' else '%s']*len(s['fields']))
   cur.executemany('INSERT INTO '+table(s['name'])+' ('+columns+') VALUES ('+placeholders+')',rows)
   cur.execute('SELECT COUNT(*) FROM '+table(s['name']));assert cur.fetchone()[0]==s['rows']
  conn.commit()
 except BaseException:
  conn.rollback();raise
 return {s['name']:s['rows'] for s,_ in data}
def main():
 p=argparse.ArgumentParser();p.add_argument('--engine',choices=['sqlite','mariadb'],default='sqlite');p.add_argument('--sqlite-file',default=':memory:');p.add_argument('--confirm-isolated-staging',action='store_true');args=p.parse_args()
 if args.engine=='sqlite':
  if args.sqlite_file!=':memory:' and Path(args.sqlite_file).exists():p.error('SQLite output file must not already exist')
  conn=sqlite3.connect(args.sqlite_file);conn.execute('PRAGMA foreign_keys=ON')
 else:
  if not args.confirm_isolated_staging:p.error('Explicit --confirm-isolated-staging required')
  import mysql.connector
  # Fixed name, no user-provided target schema. Create an empty schema manually with limited privileges.
  conn=mysql.connector.connect(host=os.environ.get('CS10_DB_HOST','127.0.0.1'),port=int(os.environ.get('CS10_DB_PORT','3306')),user=os.environ['CS10_DB_USER'],password=os.environ['CS10_DB_PASSWORD'],database='satisbank_cs10_demo_staging',autocommit=False)
 try:print(json.dumps(stage(conn,args.engine),indent=2))
 finally:conn.close()
if __name__=='__main__':main()
