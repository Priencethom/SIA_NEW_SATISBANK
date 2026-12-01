"""Independent Phase 8 artifact, integrity and isolated-schema validation. Never touches live DB."""
import ast,collections,concurrent.futures,csv,datetime as dt,hashlib,json,math,re,sqlite3,urllib.parse,zipfile
from pathlib import Path
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[3];DATA=ROOT/'datasets';OUT=DATA/'07_Final_Dataset';CHECKS=DATA/'05_Validation_Reports/Phase_08_Final_Integration';DB=OUT/'database_ready'
csv.field_size_limit(32*1024*1024)
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def js(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'),default=str)
def csvread(p):
 with Path(p).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def records(ws):
 it=ws.values;h=list(next(it));return [dict(zip(h,r)) for r in it if any(v is not None for v in r)]
results=[]
def check(name,condition,detail=None):
 results.append({'Check':name,'Result':'PASS' if condition else 'FAIL','Detail':detail})
 if not condition:print('FAIL',name,str(detail)[:300])
def equal(a,b):
 if a is None:a=''
 if b is None:b=''
 if isinstance(a,(dt.date,dt.datetime)):a=a.isoformat()
 if isinstance(b,(dt.date,dt.datetime)):b=b.isoformat()
 if isinstance(a,bool) or isinstance(b,bool):return str(a)==str(b)
 if isinstance(a,(int,float)) or isinstance(b,(int,float)):
  try:return math.isclose(float(a),float(b),rel_tol=1e-14,abs_tol=1e-14)
  except (ValueError,TypeError):return False
 if isinstance(a,str) and isinstance(b,str):
  for sep in ['T00:00:00',' 00:00:00']:
   if a.endswith(sep):a=a[:-len(sep)]
   if b.endswith(sep):b=b[:-len(sep)]
 return str(a)==str(b)
build=read(CHECKS/'BUILD_RESULT.json');metrics=read(CHECKS/'METRICS.json');baseline=read(CHECKS/'INPUT_BASELINE.json')
def intact(r):
 p=ROOT/r['Path'];return p.is_file() and p.stat().st_size==r['Bytes'] and sha(p)==r['SHA256']
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:integrity=list(pool.map(intact,baseline))
changed=[r['Path'] for r,ok in zip(baseline,integrity) if not ok]
check('Prior inputs byte-for-byte unchanged',not changed,{'Files':len(baseline),'Changed':changed})
check('Original and Phase 8 backup hash match',sha(DATA/'E_Services & products.xlsx')==sha(ROOT/build['Backup'])==build['Original_SHA256'])
phase1_backup=DATA/'06_Backup/Phase_01_Audit/E_Services & products_ORIGINAL_BACKUP.xlsx'
check('Phase 1 original backup still matches',sha(phase1_backup)==build['Original_SHA256'])
final=OUT/'E_Services & products.xlsx'
with zipfile.ZipFile(final) as z:check('XLSX archive readable and CRC valid',z.testzip() is None)
w=load_workbook(final,data_only=False);before=load_workbook(DATA/'E_Services & products.xlsx',data_only=False)
check('All original sheet names and order preserved',w.sheetnames[:len(before.sheetnames)]==before.sheetnames)
check('Required new Bank Master exists','Bank Master' in w.sheetnames)
contents={s.title:records(s) for s in w};old={s.title:records(s) for s in before}
for name in before.sheetnames:check('Original column prefix preserved: '+name,[c.value for c in w[name][1]][:before[name].max_column]==[c.value for c in before[name][1]])
for name in ['Pangasinan LGU Matrix','Pangasinan LGU Summary','Newly Collected Raw Data','Historical Offers','Raw Earlier Rates','Raw Earlier Services','Raw Updated Rates','Raw Updated Services']:
 check('Raw/history/local-presence cells preserved: '+name,all(equal(a,b) for ra,rb in zip(before[name].values,w[name].values) for a,b in zip(ra,rb)) and before[name].max_row==w[name].max_row)
for sheet,key in [('Product Catalog','Unique Product ID'),('Interest Rates','Unique Rate ID'),('Fees and Balances','Unique Fee ID'),('Loan Product Details','Loan ID'),('Source Provenance','Unique Source ID'),('Validation','Validation ID')]:
 ids=[r[key] for r in contents[sheet]]
 check('Unique primary IDs: '+sheet,len(ids)==len(set(ids)) and all(ids),len(ids))
 check('Original IDs retained: '+sheet,{r[key] for r in old[sheet]}<=set(ids))
banks={r['Bank ID'] for r in contents['Bank Master']};prods={r['Unique Product ID']:r for r in contents['Product Catalog']}
check('49 canonical bank IDs',banks=={f'SB-{i:03}' for i in range(1,50)})
for sheet in ['Interest Rates','Fees and Balances','Loan Product Details','Source Provenance']:
 bad=[r.get('Product ID') for r in contents[sheet] if re.fullmatch(r'PRD-\d{4}',str(r.get('Product ID') or '')) and (r['Product ID'] not in prods or r['Bank ID']!=prods[r['Product ID']]['Bank ID'])]
 check('Product and bank FKs: '+sheet,not bad,bad[:5])
check('All sheets frozen, filtered, styled',all(s.freeze_panes=='A2' and s.auto_filter.ref==s.dimensions and s['A1'].fill.fgColor.rgb=='00174A7E' for s in w))
check('No Excel formulas execute',not [(s.title,c.coordinate) for s in w for row in s for c in row if c.data_type=='f'])
check('No BOM/mojibake in sheet titles and headers',all('\ufeff' not in str(c.value) and 'ï»¿' not in str(c.value) for s in w for c in s[1]))
check('Conditional formatting applied',len(w['Completion'].conditional_formatting)>0 and len(w['Product Catalog'].conditional_formatting)>0)
csv_errors=[]
for entry in build['CSV_Files']:
 p=ROOT/entry['Path']
 if sha(p)!=entry['SHA256']:csv_errors.append((p.name,'hash'))
 if p.read_bytes().startswith(b'\xef\xbb\xbf'):csv_errors.append((p.name,'BOM'))
 if len(csvread(p))!=entry['Rows']:csv_errors.append((p.name,'row count'))
for sheet,rs in contents.items():
 p=OUT/'review_csv'/(re.sub(r'[^A-Za-z0-9]+','_',sheet).strip('_')+'.csv');cr=csvread(p)
 if len(cr)!=len(rs):csv_errors.append((sheet,'row count'));continue
 for i,(a,b) in enumerate(zip(rs,cr),2):
  if set(a)!=set(b) or any(not equal(a[k],b[k]) for k in a):csv_errors.append((sheet,i));break
check('All workbook CSVs match saved Excel cell values',not csv_errors,csv_errors[:15])
claims=read(DATA/'03_Cleaned_Data/Phase_07_Validation/Claims_Reviewed.json');claim_by={c['Record_ID']:c for c in claims}
audit=contents['Integration Claims'];audit_by={r['Claim ID']:r for r in audit}
check('All 5458 Phase 7 occurrences preserved',len(audit)==len(claims)==5458 and set(audit_by)==set(claim_by))
check('Every raw claim JSON preserved',all(json.loads(r['Raw Claim JSON'])==claim_by[r['Claim ID']] for r in audit))
check('30 exact duplicate claims flagged, never silently erased',sum(r['Final Disposition']=='DUPLICATE_EXCLUDED' for r in audit)==30)
approved=csvread(OUT/'approved_data/Published_Claims.csv');approved_ids={c['Record_ID'] for c in approved}
history=csvread(OUT/'approved_data/Supported_Historical_Claims.csv');hist_ids={c['Record_ID'] for c in history}
holds={r['Claim_ID'] for r in read(CHECKS/'SEMANTIC_HOLDS.json')}
check('Approved claims gated by Phase 7 and Phase 8 semantic review',len(approved)==1183 and not holds&approved_ids and all(claim_by[c]['Phase7_Status']=='VERIFIED' and not claim_by[c].get('Duplicate_Of') for c in approved_ids))
check('12 traceable historical claims separate',len(history)==12 and all(claim_by[c]['Phase7_Status']=='HISTORICAL' for c in hist_ids) and not hist_ids&approved_ids)
prov={r.get('Claim ID'):r for r in contents['Source Provenance'] if r.get('Claim ID')}
ev={r['Record_ID']:r for r in read(DATA/'03_Cleaned_Data/Phase_07_Validation/Evidence_Adequacy.json')}
check('Every integrated claim has specific provenance',all(c in prov and prov[c]['Source Key']==claim_by[c]['Source_Key'] and equal(prov[c]['Supporting Evidence'],claim_by[c]['Raw_Value']) for c in approved_ids|hist_ids))
check('Every approved and historical claim passes traceable-evidence gate',all(ev[c]['Adequate_Traceable_Support'] for c in approved_ids|hist_ids))
archive_bad=[]
for r in contents['Source Provenance']:
 if not r.get('Claim ID'):continue
 p=ROOT/r['Archive File']
 if not p.is_file() or sha(p)!=r['Archive SHA256']:archive_bad.append(r['Claim ID'])
check('Every integrated source archive hash valid',not archive_bad,archive_bad[:5])
supported=csvread(OUT/'approved_data/Supported_Product_Identities.csv');supported_ids={p['Product_ID'] for p in supported}
check('517 supported identities separated from unresolved references',len(supported)==517 and all(pid in prods and prods[pid]['Identity Assessment']=='SUPPORTED_PUBLISHED_IDENTITY' for pid in supported_ids))
check('Identity evidence and financial evidence not conflated',all('IDENTITY:'+pid in prov and prov['IDENTITY:'+pid]['Verification Status']=='IDENTITY_SUPPORTED' for pid in supported_ids))
check('Four canonical/BSP classification conflicts retained',sum(r['Classification Result']!='MATCH' for r in contents['Bank Master'])==4)
check('Canonical classifications unchanged',all(r['Canonical Classification']==next(b['Classification'] for b in read(DATA/'03_Cleaned_Data/Phase_06_Standardization/Bank_Master.json') if b['Bank_ID']==r['Bank ID']) for r in contents['Bank Master']))
for sheet,expected in [('Interest Rates',299),('Fees and Balances',77)]:
 cohort=contents[sheet][:len(old[sheet])]
 check('Fixed original cohort mapping: '+sheet,sum(r.get('Product ID') in prods for r in cohort)==expected,{'Mapped':expected,'Original Rows':len(cohort)})
check('No integrated financial claim claims current-use approval',all(not r.get('Approved for Current Use') for sheet in ['Interest Rates','Fees and Balances'] for r in contents[sheet]))
# Independent metric recomputation from the saved file and saved field-evidence JSON.
ns={'re':re,'math':math,'urllib':__import__('urllib')}
tree=ast.parse((DATA/'05_Validation_Reports/Phase_01_Audit/audit_workbook.py').read_text(encoding='utf-8'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {'text','urls','clean_url','state','known'}],type_ignores=[]),'<independent-phase1-classifier>','exec'),ns)
a1=load_workbook(DATA/'05_Validation_Reports/Phase_01_Audit/PHASE_01_DATASET_AUDIT.xlsx',read_only=True,data_only=True)
profiles=json.loads(next(r[1] for r in a1['Read_Me'].values if r[0]=='Primary profiles'))
def known(v,k):
 return False if isinstance(v,str) and v in {'NOT_DISCLOSED','NOT_ESTABLISHED','NOT_APPLICABLE','UNRESOLVED','NOT_VERIFIED','UNKNOWN'} else ns['known'](v,k)
for m in metrics:
 sheet=m['Dataset'];profile=profiles[sheet];rs=contents[sheet]
 num=sum(known(r.get(k),k) for r in rs for k in profile)
 sup=sum(known(r.get(k),k) and k in json.loads(r.get('Field Evidence JSON') or '{}') for r in rs for k in profile)
 check('Recalculated actual final completeness: '+sheet,num==m['After Substantive Cells'] and sup==m['Source Supported Profile Cells'] and len(rs)*len(profile)==m['After Denominator'])
for r in contents['Completion']:
 ms=[m for m in metrics if m['Requirement']==r['ID']];den=sum(m['After Denominator'] for m in ms)
 check('Completion aggregate '+r['ID'],equal(r['Completion Percentage'],sum(m['After Substantive Cells'] for m in ms)/den) and equal(r['Verification Percentage'],sum(m['Source Supported Profile Cells'] for m in ms)/den))
# Derive the isolated schema from the exact existing MySQL DDL; adapt syntax only.
schema=(ROOT/'database/phase3/final_schema.sql').read_text(encoding='utf-8')
def declarations(text):
 result=[];start=0;depth=0;quote=None
 for i,ch in enumerate(text):
  if quote:
   if ch==quote and (i==0 or text[i-1]!='\\'):quote=None
  elif ch in "'\"":quote=ch
  elif ch=='(':depth+=1
  elif ch==')':depth-=1
  elif ch==',' and depth==0:result.append(text[start:i].strip());start=i+1
 result.append(text[start:].strip());return result
def sqlite_ddl(table):
 block=re.search(r'CREATE TABLE '+table+r'\s*\(([\s\S]+?)\) ENGINE',schema)[1]
 block=re.sub(r"(\w+)\s+ENUM\(([^)]*)\)",lambda m:m[1]+' TEXT CHECK('+m[1]+' IN ('+m[2]+'))',block)
 block=re.sub(r'\bAUTO_INCREMENT\b|\bUNSIGNED\b','',block)
 block=re.sub(r'\bBIGINT\b|\bINT\b','INTEGER',block)
 block=re.sub(r'\bCHAR_LENGTH\b','LENGTH',block)
 # MySQL permits table constraints between columns; SQLite requires them last.
 pieces=declarations(block)
 constraints=lambda p:bool(re.match(r'^(CHECK|UNIQUE|FOREIGN|PRIMARY|CONSTRAINT)\s*\(',p,re.I) or p.upper().startswith('FOREIGN KEY'))
 block=',\n'.join([p for p in pieces if not constraints(p)]+[p for p in pieces if constraints(p)])
 return 'CREATE TABLE '+table+' ('+block+')'
manifest=read(DB/'CSV_MANIFEST.json');order=manifest['Load_Order'];db=sqlite3.connect(':memory:')
db.execute('PRAGMA foreign_keys=ON');db.create_function('regexp',2,lambda pattern,v:bool(re.search(pattern,str(v or ''))))
ddl=[]
for table in ['sb_bank_identities','sb_service_categories']+order:
 statement=sqlite_ddl(table);db.execute(statement);ddl.append(statement+';')
(CHECKS/'ISOLATED_SCHEMA.sql').write_text('\n\n'.join(ddl)+'\n',encoding='utf-8')
refs=csvread(DB/'bank_identities_REFERENCE_ONLY.csv')
db.executemany('INSERT INTO sb_bank_identities(bank_id,official_name,bank_classification) VALUES (?,?,?)',[(r['bank_id'],r['official_name'],r['bank_classification']) for r in refs])
tabledata={};staging_errors=[]
for table in order:
 rs=csvread(DB/(table+'.csv'));tabledata[table]=rs
 expected=[r[1] for r in db.execute('PRAGMA table_info('+table+')')]
 with (DB/(table+'.csv')).open(encoding='utf-8',newline='') as f:h=next(csv.reader(f))
 check('Exact existing-schema CSV columns: '+table,h==expected)
 # VARCHAR/CHAR maximums and explicit date types are not enforced by SQLite: check separately.
 original=re.search(r'CREATE TABLE '+table+r'\s*\(([\s\S]+?)\) ENGINE',schema)[1]
 for col,size in re.findall(r'\b(\w+)\s+(?:VARCHAR|CHAR)\((\d+)\)',original):
  for r in rs:
   if len(r[col])>int(size):staging_errors.append((table,col,'length',len(r[col]),size))
 for col in re.findall(r'\b(\w+)\s+DATE\b',original):
  for r in rs:
   if r[col]:
    try:dt.date.fromisoformat(r[col])
    except ValueError:staging_errors.append((table,col,'date',r[col]))
 sql='INSERT INTO '+table+'('+','.join(h)+') VALUES ('+','.join('?' for _ in h)+')'
 try:db.executemany(sql,[[None if r[k]=='' else r[k] for k in h] for r in rs])
 except sqlite3.IntegrityError as ex:staging_errors.append((table,str(ex)))
check('Existing-schema types, lengths and isolated relational load',not staging_errors,staging_errors[:10])
check('Isolated FK audit clean',not list(db.execute('PRAGMA foreign_key_check')))
check('Isolated staging count matches manifest',db.execute('SELECT COUNT(*) FROM sb_stage_records').fetchone()[0]==1943)
check('No staged unresolved, held, duplicate or historical financial claims',all(r['record_key'] in approved_ids for r in tabledata['sb_stage_records'] if r['entity_type'] in {'RATE','FEE','OTHER'}))
check('No invented operational VERIFIED reviewer or validity dates',all(r['verification_status']=='CORROBORATED' and not r['reviewed_by'] and not r['verified_on'] and not r['valid_until'] for r in tabledata['sb_source_evidence']))
check('No current availability invented in services',all(r['availability']=='Unverified' and not r['service_id'] for r in tabledata['sb_stage_service_evidence']))
check('All staged raw_payloads exact source JSON',all(json.loads(r['raw_payload'])==claim_by[r['record_key']] for r in tabledata['sb_stage_records'] if r['record_key'] in approved_ids))
check('Every approved claim represented exactly once in staging',collections.Counter(r['record_key'] for r in tabledata['sb_stage_records'] if r['record_key'] in approved_ids)==collections.Counter(approved_ids))
manifest_errors=[r['Path'] for r in manifest['Files'] if sha(ROOT/r['Path'])!=r['SHA256'] or len(csvread(ROOT/r['Path']))!=r['Rows']]
check('Staging CSV manifests match files',not manifest_errors,manifest_errors)
# Negative tests prove rejection of representative invalid payloads in isolated savepoints.
def reject(name,sql,args):
 db.execute('SAVEPOINT negative')
 rejected=False
 try:db.execute(sql,args)
 except sqlite3.IntegrityError:rejected=True
 finally:db.execute('ROLLBACK TO negative');db.execute('RELEASE negative')
 check('Negative isolated test: '+name,rejected)
reject('invalid bank FK','UPDATE sb_stage_products SET bank_id=? WHERE stage_id=(SELECT MIN(stage_id) FROM sb_stage_products)',('SB-999',))
reject('cross-bank product FK','UPDATE sb_stage_rates SET bank_id=? WHERE stage_id=(SELECT MIN(stage_id) FROM sb_stage_rates)',('SB-999',))
reject('unsupported enum','UPDATE sb_stage_service_evidence SET availability=? WHERE stage_id=(SELECT MIN(stage_id) FROM sb_stage_service_evidence)',('CONFIRMED_FOREVER',))
reject('unjustified VERIFIED evidence','UPDATE sb_source_evidence SET verification_status=? WHERE evidence_id=1',('VERIFIED',))
reject('invalid raw JSON','UPDATE sb_stage_records SET raw_payload=? WHERE stage_id=1',('{invalid',))
reject('product scope missing FK','UPDATE sb_stage_rates SET product_id=NULL,scope_type=? WHERE stage_id=(SELECT MIN(stage_id) FROM sb_stage_rates)',('PRODUCT',))
reject('negative fee','UPDATE sb_stage_fees SET fee_amount=-1 WHERE stage_id=(SELECT MIN(stage_id) FROM sb_stage_fees)',())
reject('mismatched rate period','UPDATE sb_stage_rates SET annual_rate=5,rate_period=? WHERE stage_id=(SELECT MIN(stage_id) FROM sb_stage_rates)',('MONTHLY',))
reject('reversed effective dates','UPDATE sb_stage_fees SET effective_date=?,expiration_date=? WHERE stage_id=(SELECT MIN(stage_id) FROM sb_stage_fees)',('2026-12-31','2026-01-01'))
reject('duplicate product ID','INSERT INTO sb_stage_products SELECT * FROM sb_stage_products LIMIT 1',())
db.close()
summary={'Checks':len(results),'Passed':sum(r['Result']=='PASS' for r in results),'Failed':sum(r['Result']=='FAIL' for r in results),'Results':results,'Input_Files_Checked':len(baseline),'Input_Changes':changed,'Live_Database_Accessed':False,'Engine_Limitation':'SQLite compatibility harness derived from existing MySQL DDL. No MySQL server or live connection used.'}
(CHECKS/'VALIDATION_RESULTS.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
with (CHECKS/'VALIDATION_RESULTS.csv').open('w',encoding='utf-8',newline='') as f:
 cw=csv.DictWriter(f,fieldnames=['Check','Result','Detail'],lineterminator='\n');cw.writeheader();cw.writerows({**r,'Detail':js(r['Detail'])} for r in results)
print(js({k:v for k,v in summary.items() if k!='Results'}))
if summary['Failed']:raise SystemExit(1)
