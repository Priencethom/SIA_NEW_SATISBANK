"""Read-only live inspection, auth compatibility and Phase 3 documentation export."""
from common import *
from migrate import INVENTORY,MIG,check_baseline
from collections import Counter,defaultdict
from xml.sax.saxutils import escape
conn=connection();check_baseline(conn);cur=conn.cursor(dictionary=True)
columns=[];relations=[];indexes=[];counts={};ddl={}
alltables=['users','user_preferences']+[t['name'] for t in INVENTORY['tables']]
for name in alltables:
 cur.execute('SHOW COLUMNS FROM '+quote(name));cols=cur.fetchall()
 for c in cols:columns.append(dict(table_name=name,column_name=c['Field'],sql_type=c['Type'],nullable=c['Null'],column_key=c['Key'],default=c['Default'],extra=c['Extra']))
 cur.execute('SHOW INDEX FROM '+quote(name));indexes.extend([dict(table_name=name,index_name=r['Key_name'],non_unique=r['Non_unique'],position=r['Seq_in_index'],column_name=r['Column_name']) for r in cur.fetchall()])
 cur.execute('SELECT COUNT(*) AS n FROM '+quote(name));counts[name]=cur.fetchone()['n']
 cur.execute('SHOW CREATE TABLE '+quote(name));ddl[name]=cur.fetchone()['Create Table']
cur.execute('SELECT TABLE_NAME,CONSTRAINT_NAME,COLUMN_NAME,REFERENCED_TABLE_NAME,REFERENCED_COLUMN_NAME,ORDINAL_POSITION FROM information_schema.KEY_COLUMN_USAGE WHERE TABLE_SCHEMA=%s AND REFERENCED_TABLE_NAME IS NOT NULL ORDER BY TABLE_NAME,CONSTRAINT_NAME,ORDINAL_POSITION',(DB_CONFIG['database'],))
relations=cur.fetchall()
write_csv(HERE/'docs/data_dictionary.csv',columns)
write_csv(HERE/'docs/foreign_keys.csv',relations)
write_csv(HERE/'docs/indexes.csv',indexes)
# Complete schema-only snapshot: original definitions + additive schema, never account rows.
(HERE/'final_schema.sql').write_text('-- Complete Phase 3 schema-only bootstrap for an EMPTY database. No records or credentials.\n\n'+ddl['users']+';\n\n'+ddl['user_preferences']+';\n\n'+MIG.read_text(encoding='utf-8'),encoding='utf-8')
purpose={t['name']:t['purpose'] for t in INVENTORY['tables']};purpose.update(users='Existing authentication/accounts; preserved exactly',user_preferences='Existing JSON preferences and eight-question answers; preserved exactly')
lines=['# Database Data Dictionary','','All columns/types/nullability/keys below are introspected from the implemented MariaDB schema. No account values are included. Nullable financial fields do not imply zero. Enum defaults are workflow defaults, not evidence of facts.']
for n in alltables:
 lines+=['','## '+n,'',purpose[n],'','| Column | Type | Nullable | Key | Default |','| --- | --- | --- | --- | --- |']
 for c in columns:
  if c['table_name']==n:lines.append('| '+' | '.join(str(c[k]).replace('|','\\|') for k in ['column_name','sql_type','nullable','column_key','default'])+' |')
 lines+=['','```sql',ddl[n]+';','```']
(HERE/'docs/DATA_DICTIONARY.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
# Full Mermaid source with nullable and unique FK cardinalities inferred from actual constraints.
groups=defaultdict(list)
for r in relations:groups[(r['TABLE_NAME'],r['CONSTRAINT_NAME'],r['REFERENCED_TABLE_NAME'])].append(r)
fkcolumns={(r['TABLE_NAME'],r['COLUMN_NAME']) for r in relations}
mermaid=['erDiagram']
for n in alltables:
 mermaid+=['    '+n+' {']
 for c in columns:
  if c['table_name']!=n:continue
  typ=c['sql_type'].split('(')[0].split()[0]
  marks=[]
  if c['column_key']=='PRI':marks.append('PK')
  if (n,c['column_name']) in fkcolumns:marks.append('FK')
  mermaid.append('        '+typ+' '+c['column_name']+(' '+','.join(marks) if marks else ''))
 mermaid+=['    }']
for (child,constraint,parent),items in groups.items():
 nullable=any(c['nullable']=='YES' for c in columns if c['table_name']==child and c['column_name'] in {i['COLUMN_NAME'] for i in items})
 ixgroups=defaultdict(set)
 for i in indexes:
  if i['table_name']==child and i['non_unique']==0:ixgroups[i['index_name']].add(i['column_name'])
 unique=any({i['COLUMN_NAME'] for i in items}==s for s in ixgroups.values())
 mermaid+=['    '+parent+' '+('o|' if nullable else '||')+'--'+('o|' if unique else 'o{')+' '+child+' : "'+','.join(i['COLUMN_NAME'] for i in items)+'"']
(HERE/'docs/schema_erd.mmd').write_text('\n'.join(mermaid)+'\n',encoding='utf-8')
# Render a standalone, offline table-relationship SVG; full attributes are in Mermaid/dictionary.
positions={};width=2200;cardw=330;cardh=72;gapx=30;gapy=42
for i,n in enumerate(alltables):positions[n]=(24+(i%6)*(cardw+gapx),64+(i//6)*(cardh+gapy))
height=100+((len(alltables)+5)//6)*(cardh+gapy)
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="SatisBank Phase 3 entity relationship overview">','<defs><marker id="arrow" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7" fill="#8494aa"/></marker></defs>','<rect width="100%" height="100%" fill="#f5f8fc"/>','<text x="24" y="30" font-family="Arial" font-size="21" fill="#102442">SatisBank 2.0 — Phase 3 ERD (table relationships)</text>']
for (child,constraint,parent),items in groups.items():
 if child not in positions or parent not in positions:continue
 x1,y1=positions[child];x2,y2=positions[parent];x1+=cardw/2;y1+=cardh;x2+=cardw/2
 svg.append(f'<path d="M{x1},{y1} C{x1},{y1+28} {x2},{y2-28} {x2},{y2}" fill="none" stroke="#8494aa" opacity="0.36" marker-end="url(#arrow)"><title>{escape(child+" → "+parent+": "+",".join(i["COLUMN_NAME"] for i in items))}</title></path>')
for n,(x,y) in positions.items():
 color='#1b674e' if n.startswith('sb_operational') else '#9a5b16' if n.startswith('sb_stage') else '#79459b' if n.startswith('sb_demo') else '#164b8e'
 pk=', '.join(c['column_name'] for c in columns if c['table_name']==n and c['column_key']=='PRI')
 svg+= [f'<g><title>{escape(purpose[n])}</title><rect x="{x}" y="{y}" width="{cardw}" height="{cardh}" rx="8" fill="white" stroke="{color}"/><rect x="{x}" y="{y}" width="7" height="{cardh}" rx="3" fill="{color}"/><text x="{x+18}" y="{y+27}" font-family="Arial" font-weight="bold" font-size="13" fill="{color}">{escape(n)}</text><text x="{x+18}" y="{y+49}" font-family="Arial" font-size="11" fill="#51627a">PK: {escape(pk)}</text></g>']
svg+=['</svg>'];(HERE/'docs/schema_erd.svg').write_text('\n'.join(svg),encoding='utf-8')
# Actual cleaned-manifest mapping. Nothing is registered or imported into the database.
mp=APP/'datasets/validation/data_quality_reports/cleaned_dataset_manifest.csv'
with mp.open(encoding='utf-8',newline='') as f:manifest=list(csv.DictReader(f))
targets={
'bank_master.csv':'sb_stage_records + sb_stage_bank_evidence; sb_bank_identities identity-only in Phase 4',
'bank_classification.csv':'sb_stage_records + sb_stage_bank_evidence',
'bank_official_profiles.csv':'sb_stage_records + sb_stage_bank_evidence',
'operating_license_verification.csv':'sb_stage_records + sb_stage_bank_evidence',
'digital_bank_coverage.csv':'sb_stage_records + sb_stage_bank_evidence',
'branch_candidates.csv':'sb_stage_records + sb_stage_branch_candidates',
'locality_evidence.csv':'sb_stage_records + sb_stage_presence',
'branch_presence_matrix.csv':'sb_stage_records + sb_stage_presence',
'pangasinan_geographic_coverage.csv':'sb_localities + sb_stage_records + sb_stage_presence (review canonical overlap)',
'pangasinan_lgu_summary.csv':'reference overlap; derive a view after reconciliation',
'pangasinan_lgu_matrix.csv':'sb_stage_records + sb_stage_presence (reconcile duplicate representation)',
'bank_coverage.csv':'reference/derived coverage; do not duplicate bank identity facts',
'service_taxonomy.csv':'sb_service_categories (Phase 4 only)',
'service_aliases.csv':'sb_service_aliases (Phase 4 only)',
'bank_service_evidence.csv':'sb_stage_records + sb_stage_service_evidence',
'service_availability.csv':'sb_stage_records + sb_stage_service_evidence; choose canonical derived evidence to avoid duplication',
'loan_types.csv':'sb_stage_records + sb_stage_service_evidence (unsupported subtypes nullable)',
'product_catalog.csv':'sb_stage_records + sb_stage_products',
'loan_product_details.csv':'sb_stage_records + sb_stage_products; loan ID/amount/eligibility details retained in raw_payload until reviewed typed extension',
'product_mapping_crosswalk.csv':'sb_stage_records + sb_product_mapping_decisions',
'bank_id_crosswalk.csv':'sb_stage_records + sb_legacy_bank_crosswalk + reviewed sb_bank_aliases',
'onboarding_option_mappings.csv':'sb_stage_records + sb_onboarding_option_mappings',
'interest_rates.csv':'sb_stage_records + sb_stage_rates',
'fees_and_balances.csv':'sb_stage_records + sb_stage_fees',
'BSP_Secondary_Data.csv':'sb_stage_records (SECONDARY); sb_secondary_indicators only after scoped verification'}
mapping=[]
for r in manifest:
 name=Path(r['cleaned_file'] or r['source_file']).name;status=r['readiness_status']
 if status=='QUARANTINED':target='NO APPLICATION DATABASE IMPORT; retain restricted files outside database'
 elif status=='REFERENCE ONLY':target='NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval'
 elif status=='DEMO ONLY':target='sb_demo_responses' if 'Responses' in name else 'sb_demo_reviews' if 'Reviews' in name else 'sb_demo_metrics'
 else:target=targets.get(name,'REVIEW mapping before Phase 4')
 mapping.append(dict(dataset=r['cleaned_file'] or r['source_file'],readiness_status=status,available_records=r['records'],proposed_tables=target,phase3_rows_imported=0,release_rule='No import in Phase 3; Phase 4 manifest/hash/target checks required; operational release needs independent scoped verification'))
write_csv(HERE/'docs/dataset_to_table_mapping.csv',mapping)
# Read-only authentication compatibility checks; never run test_auth.py against live database.
from app import app
client=app.test_client();auth=[]
for path in ['/login','/register','/forgot-password','/privacy-policy','/terms-and-conditions']:
 response=client.get(path);auth.append(dict(path=path,status=response.status_code,passed=response.status_code==200))
with client.session_transaction() as state:state.clear();state['guest']=True
for path in ['/dashboard','/comparison','/analytics','/bank-profile','/nearby-banks','/how-it-works']:
 response=client.get(path);auth.append(dict(path='guest '+path,status=response.status_code,passed=response.status_code==200))
for path in ['/survey','/profile','/recommendations','/save-banks']:
 response=client.get(path);auth.append(dict(path='guest '+path,status=response.status_code,passed=response.status_code==302))
cur.execute('SELECT id,username,full_name,role,session_version,onboarding_completed FROM users ORDER BY id LIMIT 1');user=cur.fetchone()
with client.session_transaction() as state:
 state.clear();state.update(user_id=user['id'],user=user['full_name'] or user['username'],role=user['role'],session_version=user['session_version'])
for path in ['/dashboard','/survey']:
 response=client.get(path);expected=200 if path=='/survey' or user['onboarding_completed'] else 302
 auth.append(dict(path='existing authenticated '+path,status=response.status_code,passed=response.status_code==expected))
check_baseline(conn)
new_empty=all(v==0 for n,v in counts.items() if n.startswith('sb_') and n!='sb_schema_migrations')
viewcounts={}
for n in INVENTORY['views']:
 cur.execute('SELECT COUNT(*) AS n FROM '+quote(n));viewcounts[n]=cur.fetchone()['n']
result={'database_version':None,'new_tables':len(INVENTORY['tables']),'existing_tables_preserved':2,'total_tables':len(alltables),'release_views':len(INVENTORY['views']),'all_dataset_tables_empty':new_empty,'migration_ledger_rows':counts['sb_schema_migrations'],'existing_users':counts['users'],'existing_preferences':counts['user_preferences'],'record_and_schema_integrity_unchanged':True,'preexisting_files_unchanged':True,'public_view_counts':viewcounts,'authentication_checks':auth,'authentication_checks_passed':sum(r['passed'] for r in auth),'backup_sha256_matches':sha(BACKUP)==json.loads(BASELINE.read_text())['backup_sha256'],'manifest_entries_mapped':len(mapping),'readiness_counts':dict(Counter(r['readiness_status'] for r in manifest))}
cur.execute('SELECT VERSION() AS v');result['database_version']=cur.fetchone()['v']
write_json(HERE/'validation/live_validation_results.json',result)
write_csv(HERE/'validation/table_record_counts.csv',[dict(table=n,records=count) for n,count in counts.items()])
write_json(HERE/'validation/existing_record_integrity.json',{'before':json.loads(BASELINE.read_text())['existing_tables'],'after':fingerprint(conn,['users','user_preferences']),'unchanged':True,'source_and_application_file_count':len(json.loads(BASELINE.read_text())['existing_files']),'phase2_baseline_preserved':True})
cur.close();conn.close()
assert new_empty and all(r['passed'] for r in auth) and all(v==0 for v in viewcounts.values())
print('Live validation passed:',len(alltables),'tables;',len(INVENTORY['views']),'empty release views;',len(auth),'read-only auth compatibility checks; no dataset imports.')
