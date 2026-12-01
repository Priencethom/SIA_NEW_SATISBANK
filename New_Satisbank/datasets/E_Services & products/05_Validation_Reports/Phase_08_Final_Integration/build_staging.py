"""Produce CSVs aligned to the existing MySQL staging schema; never imports live data."""
import collections,csv,datetime as dt,hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];DATA=ROOT/'datasets'
P6=DATA/'03_Cleaned_Data/Phase_06_Standardization';P7=DATA/'03_Cleaned_Data/Phase_07_Validation'
OUT=DATA/'07_Final_Dataset';DB=OUT/'database_ready';CHECKS=DATA/'05_Validation_Reports/Phase_08_Final_Integration'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def js(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'),default=str)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rel(p):return Path(p).relative_to(ROOT).as_posix()
def write(p,rows,h=None):
 p.parent.mkdir(parents=True,exist_ok=True);h=h or list(rows[0])
 with p.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=h,lineterminator='\n');w.writeheader()
  for r in rows:w.writerow({k:'' if r.get(k) is None else js(r[k]) if isinstance(r[k],(dict,list)) else r[k] for k in h})
 return {'Path':rel(p),'Rows':len(rows),'SHA256':sha(p),'Columns':h}
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def iso(v):return v if re.fullmatch(r'\d{4}-\d{2}-\d{2}',str(v or '')) else None
schema=(ROOT/'database/phase3/final_schema.sql').read_text(encoding='utf-8')
# Split SQL declarations only at top-level commas, preserving ENUM/CHECK lists.
def parts(s):
 result=[];start=0;level=0;quote=None
 for i,c in enumerate(s):
  if quote:
   if c==quote and (i==0 or s[i-1]!='\\'):quote=None
  elif c in "'\"":quote=c
  elif c=='(':level+=1
  elif c==')':level-=1
  elif c==',' and level==0:result.append(s[start:i].strip());start=i+1
 result.append(s[start:].strip());return result
def block(table):
 m=re.search(r'CREATE TABLE '+table+r'\s*\(([\s\S]+?)\) ENGINE',schema)
 assert m,table
 return parts(m[1])
def columns(table):return [p.split()[0] for p in block(table) if p.split()[0].upper() not in {'UNIQUE','FOREIGN','CHECK','PRIMARY','CONSTRAINT','KEY'} and not p.upper().startswith(('UNIQUE(','CHECK('))]
tables=['sb_source_files','sb_dataset_registry','sb_import_batches','sb_source_evidence','sb_stage_records','sb_stage_bank_evidence','sb_stage_products','sb_stage_rates','sb_stage_fees','sb_stage_service_evidence']
rows={t:[] for t in tables}
def add(table,**kw):
 cols=columns(table);assert set(kw)<=set(cols),(table,set(kw)-set(cols))
 r={k:kw.get(k) for k in cols};rows[table].append(r);return r
sources={s['Source_Key']:s for s in read(P6/'Sources.json')}
banks=read(P6/'Bank_Master.json');bi={b['Bank_ID']:b for b in banks}
products=[p for p in read(P7/'Products_Reviewed.json') if p['Phase7_Identity_Result']=='SUPPORTED_PUBLISHED_IDENTITY']
prod={p['Product_ID']:p for p in products}
with (OUT/'approved_data/Published_Claims.csv').open(encoding='utf-8',newline='') as f:approved_ids={r['Record_ID'] for r in csv.DictReader(f)}
claims=[c for c in read(P7/'Claims_Reviewed.json') if c['Record_ID'] in approved_ids]
identities={r['Bank_ID']:r for r in read(P7/'Bank_Identity_Class.json')}
feeattrs={'FEE','OPENING_BALANCE','MAINTAINING_BALANCE','MIN_EARNING_BALANCE','VIRTUAL_CARD_ACTIVATION_DEPOSIT'}
payload=[]
def payload_add(key,entity,bid,pid,value,source,locator):
 payload.append({'record_key':key,'entity_type':entity,'bank_id':bid,'product_id':pid,'source_key':source,'evidence_locator':locator,'raw_payload':js(value)})
for b in banks:payload_add('BANK8-'+b['Bank_ID'],'BANK',b['Bank_ID'],None,{'Canonical':b,'Regulatory':identities[b['Bank_ID']],'Use_Restriction':'IDENTITY_REFERENCE_NO_OPERATION_CHANGE'},'BANK_MASTER',None)
for p in products:payload_add(p['Product_ID'],'PRODUCT',p['Bank_ID'],p['Product_ID'],p,p['Identity_Reason'].split(' | ')[-1],p.get('Evidence_Locator'))
for c in claims:
 entity='RATE' if c['Attribute']=='INTEREST_RATE' else 'FEE' if c['Attribute'] in feeattrs else 'OTHER'
 payload_add(c['Record_ID'],entity,c['Bank_ID'],c.get('Product_ID'),c,c['Source_Key'],c.get('Evidence_Locator'))
groups=collections.defaultdict(list)
for p in products:groups[(p['Bank_ID'],p['Service_Category'])].append(p)
for (bid,category),ps in sorted(groups.items()):
 p=ps[0];key='SVC8-'+hashlib.sha256((bid+'|'+category).encode()).hexdigest()[:16].upper()
 payload_add(key,'SERVICE',bid,None,{'Bank_ID':bid,'Raw_Category':category,'Product_IDs':[p['Product_ID'] for p in ps],'Published_Identity_Support':True,'Current_Availability':'UNVERIFIED','Restriction':'No current, local or channel availability certification'},p['Identity_Reason'].split(' | ')[-1],p.get('Evidence_Locator'))
DB.mkdir(parents=True,exist_ok=True)
manifest=[]
payloadfile=DB/'stage_payload.csv';payload_info=write(payloadfile,payload);manifest.append(payload_info)
# Timestamps represent package observation, not inferred source publication/effective times.
observed=dt.datetime.now(dt.timezone.utc).replace(microsecond=0).strftime('%Y-%m-%d %H:%M:%S')
file_ids={}
def file_add(path,hashvalue,kind):
 key=(path,hashvalue)
 if key not in file_ids:
  fid=len(file_ids)+1;file_ids[key]=fid
  add('sb_source_files',source_file_id=fid,source_file=path,source_sha256=hashvalue,source_kind=kind,observed_at=observed)
 return file_ids[key]
payload_fid=file_add(rel(payloadfile),sha(payloadfile),'CSV')
archive_for={}
used={r['source_key'] for r in payload if r['source_key']!='BANK_MASTER'}
for key in sorted(used):
 s=sources[key];path=s['Archive_File'];assert sha(ROOT/path)==s['Archive_SHA256']
 archive_for[key]=file_add(path,s['Archive_SHA256'],'DOCUMENT' if Path(path).suffix.lower()=='.pdf' else 'WEB_SNAPSHOT')
bp=identities[banks[0]['Bank_ID']]['Source_File']
archive_for['BANK_MASTER']=file_add(bp,sha(ROOT/bp),'WEB_SNAPSHOT')
payloadmanifest={'Schema':rel(ROOT/'database/phase3/final_schema.sql'),'Schema_SHA256':sha(ROOT/'database/phase3/final_schema.sql'),'Payload':payload_info,'Archive_Sources':[r for r in rows['sb_source_files'] if r['source_file_id']!=payload_fid],'Observed_At_UTC':observed,'Scope':'STAGING ONLY. Package-local surrogate IDs; rebase against live natural keys before any separately approved import.'}
dump(DB/'PAYLOAD_MANIFEST.json',payloadmanifest);mh=sha(DB/'PAYLOAD_MANIFEST.json')
did='SERVICES_PRODUCTS_PHASE08'
add('sb_dataset_registry',dataset_id=did,source_path=rel(payloadfile),source_sha256=sha(payloadfile),readiness_status='STAGING ONLY',data_class='BANKING',expected_rows=len(payload),manifest_sha256=mh)
add('sb_import_batches',batch_id=1,dataset_id=did,readiness_status='STAGING ONLY',data_class='BANKING',target_layer='STAGING',batch_status='PENDING',idempotency_key='PHASE08-'+sha(payloadfile)[:40],records_accepted=0,records_rejected=0)
for i,r in enumerate(payload,1):
 entity=r['entity_type'];value=json.loads(r['raw_payload']);key=r['source_key'];bid=r['bank_id'];pid=r['product_id']
 if key=='BANK_MASTER':url=identities[bid]['Source_URL']
 else:url=sources[key]['Official_URL']
 scope='RATE_TERMS' if entity=='RATE' else 'FEE_TERMS' if entity=='FEE' else 'PRODUCT_TERMS' if entity=='PRODUCT' else 'SERVICE_AVAILABILITY' if entity=='SERVICE' else 'HISTORICAL_IDENTITY' if entity=='BANK' else 'OTHER'
 add('sb_source_evidence',evidence_id=i,source_file_id=archive_for[key],source_row=None,source_url=url,subject_bank_id=bid,evidence_scope=scope,verification_status='CORROBORATED',evidence_summary=js({'Source_Key':key,'Locator':r['evidence_locator'],'Original_Claim_ID':r['record_key'],'Scope':'Published support only; no current operational validity or invented reviewer/expiry'}))
 mapping='EXACT_MATCH' if pid else 'NOT_APPLICABLE'
 add('sb_stage_records',stage_id=i,batch_id=1,dataset_id=did,target_layer='STAGING',data_class='BANKING',entity_type=entity,source_file_id=payload_fid,source_file=rel(payloadfile),source_row=i+1,source_sha256=sha(payloadfile),record_key=r['record_key'],raw_payload=r['raw_payload'],verification_status='PARTIAL' if entity in {'BANK','SERVICE'} else 'CORROBORATED',mapping_status=mapping,source_evidence_id=i)
 if entity=='BANK':
  b=value['Canonical'];add('sb_stage_bank_evidence',stage_id=i,entity_type=entity,bank_id=bid,proposed_bank_id=bid,source_operating_status='Unknown; no operation change proposed',source_classification=b['Classification'],raw_official_name=b['Canonical_Bank_Name'])
 elif entity=='PRODUCT':
  p=value;add('sb_stage_products',stage_id=i,entity_type=entity,product_id=pid,bank_id=bid,product_name=p['Official_Product_Name'],service_id=None,raw_category=p['Service_Category'],product_status_raw='IDENTITY_SUPPORTED_DETAILS_PARTIAL')
 elif entity in {'RATE','FEE'}:
  c=value;num=c.get('Numeric_Value');unit=str(c.get('Unit') or '');qual=c.get('Numeric_Qualifier')
  scalar=num if qual in {'EXACT','EXPLICIT_NONE'} and isinstance(num,(int,float)) else None
  common={'stage_id':i,'entity_type':entity,'bank_id':bid,'product_id':pid,'service_id':None,'scope_type':'PRODUCT' if pid else 'BANK','product_mapping_status':'EXACT_MATCH' if pid else 'NOT_APPLICABLE','currency':c.get('Currency'),'effective_date':iso(c.get('Effective_Date')),'expiration_date':iso(c.get('Expiration_Date')),'disclosure_status':'CONDITIONAL','conditions_raw':js({k:c.get(k) for k in ['Conditions','Channel','Client','Customer_Type','Financial_Basis','Numeric_Qualifier','Tier_Application','Eligible_Balance_Cap','Temporal_Status','Verification_Scope']})}
  if entity=='RATE':
   period={'PER_ANNUM':'ANNUAL','PER_MONTH':'MONTHLY'}.get(c.get('Rate_Period'),'UNKNOWN')
   scalar=scalar if unit=='PERCENT_AS_PUBLISHED' else None
   common.update(rate_id=r['record_key'],published_rate_raw=str(c.get('Raw_Value')),rate_period=period,rate_unit='PERCENTAGE_POINTS' if unit=='PERCENT_AS_PUBLISHED' else 'UNKNOWN',annual_rate=scalar if period=='ANNUAL' else None,monthly_rate=scalar if period=='MONTHLY' else None,minimum_rate=c.get('Numeric_Min'),maximum_rate=c.get('Numeric_Max'),rate_type_raw=c.get('Financial_Basis'),tier_raw=js({k:c.get(k) for k in ['Tenor','Balance_From','Balance_To','Tier_Application','Eligible_Balance_Cap']}),minimum_deposit=None)
  else:
   # Percentage fees and denomination-unknown values remain raw text, never currency amounts.
   money=scalar if c.get('Currency') and (unit.startswith(c['Currency']) or unit=='CURRENCY_AMOUNT' or (not unit and '%' not in str(c.get('Raw_Value')))) and 'PER_200' not in unit else None
   a=c['Attribute']
   common.update(fee_id=r['record_key'],fee_schedule_raw=str(c.get('Raw_Value')),fee_category_raw=a,fee_amount=money if a=='FEE' else None,maintaining_balance=money if a=='MAINTAINING_BALANCE' else None,initial_deposit=money if a=='OPENING_BALANCE' else None,balance_to_earn_interest=money if a=='MIN_EARNING_BALANCE' else None,frequency_raw=c.get('Fee_Frequency'))
  add('sb_stage_rates' if entity=='RATE' else 'sb_stage_fees',**common)
 elif entity=='SERVICE':
  add('sb_stage_service_evidence',stage_id=i,entity_type=entity,bank_id=bid,service_id=None,raw_service_category=value['Raw_Category'],availability='Unverified',availability_basis='PUBLISHED_IDENTITIES_NOT_CURRENT_AVAILABILITY',raw_availability=r['raw_payload'])
for table in tables:manifest.append(write(DB/(table+'.csv'),rows[table],columns(table)))
manifest.append(write(DB/'bank_identities_REFERENCE_ONLY.csv',[{'bank_id':b['Bank_ID'],'official_name':b['Canonical_Bank_Name'],'bank_classification':b['Classification']} for b in banks]))
dump(DB/'CSV_MANIFEST.json',{'Files':manifest,'Load_Order':tables,'Package_Local_IDs':True,'NULL_Representation':'Empty CSV cell; convert to SQL NULL, not zero or empty numeric/date','Readiness':'STAGING ONLY; no live import performed'})
(DB/'README.md').write_text("""# Phase 8 database-ready staging CSVs

These CSV columns follow database/phase3/final_schema.sql. UTF-8 without BOM; LF records; quoted multiline text; an empty cell is SQL NULL. Read with a real CSV parser. Never coerce missing values into zero.

This is a staging package, not an operational-data deployment. Load only into an isolated, empty staging namespace for review. CSV_MANIFEST.json gives dependency order and checksums. bank_identities_REFERENCE_ONLY.csv supplies 49 existing canonical identities for isolated FK tests; it does not authorize replacing live bank identities/classifications.

All BIGINT IDs are package-local. Any future live load requires natural-key reconciliation and surrogate-ID rebasing across all foreign keys. Batch status is PENDING: no import has occurred. Existing service taxonomy IDs are intentionally NULL until an approved mapping exists.

Phase 7 published-claim VERIFIED is represented as CORROBORATED in the existing schema because schema VERIFIED additionally requires a reviewer, verified_on and valid_until. None are invented. The original Phase 7 status remains in raw_payload. Historical terms are separate under ../approved_data and are not loaded as current staging claims. The seven semantic fee holds are audit-only.

stage_payload.csv preserves exact field wording, currency/period/fee basis, conditions, parent-product relationships and source locators. Percentage fees are not currency amounts. APR/EIR/add-on periods are not converted. Partial publication/effective dates stay in raw_payload; DATE fields only accept complete explicit dates. Package observation timestamps are UTC generation times, not source publication times.

Named loan amount/term/eligibility/documents are OTHER claim payloads because the existing staging schema has no loan-detail table. No schema change is proposed or performed. Service evidence says Unverified for current availability while preserving supported published product identities. BSP authority or a bank's classification never proves product/branch availability.

Validation uses existing-schema-derived types, ENUMs, checks and foreign keys in an isolated SQLite compatibility harness. This is not a MySQL server execution test. Review ../SERVICES_AND_PRODUCTS_FINAL_REPORT.md and the Phase 8 validation results before a separately authorized import.
""",encoding='utf-8')
dump(CHECKS/'STAGING_RESULT.json',{'Tables':{t:len(v) for t,v in rows.items()},'Payload_Rows':len(payload),'Manifest_SHA256':sha(DB/'CSV_MANIFEST.json'),'Live_Import_Performed':False})
print(js({'Staging_Rows':len(payload),'Tables':{t:len(v) for t,v in rows.items()}}))
