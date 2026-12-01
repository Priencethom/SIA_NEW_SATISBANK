"""Independent artifact, source-trace, completeness and preservation checks for Phase7."""
import ast,csv,hashlib,json,math,re,urllib.parse,zipfile,concurrent.futures
from collections import Counter,defaultdict
from pathlib import Path
from openpyxl import load_workbook
from evidence_phase07 import locate,archive_ok,numbers,value_support
ROOT=Path(__file__).resolve().parents[3];TAG='Phase_07_Validation';OUT=Path(__file__).parent;C=ROOT/'datasets/03_Cleaned_Data'/TAG
def rd(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
tests=[]
def check(name,value,detail):tests.append({'Test':name,'Result':'PASS' if value else 'FAIL','Detail':detail})
rows=rd(C/'Claims_Reviewed.json');ev={r['Record_ID']:r for r in rd(C/'Evidence_Adequacy.json')}
before=rd(ROOT/'datasets/03_Cleaned_Data/Phase_06_Standardization/Claims_All.json');B={r['Record_ID']:r for r in before}
products=rd(C/'Products_Reviewed.json');PM={p['Product_ID']:p for p in products};banks=rd(C/'Bank_Identity_Class.json');BM={r['Bank_ID']:r for r in banks}
check('Every Phase6record preserved',len(rows)==len(before) and {r['Record_ID'] for r in rows}==set(B),'No dropped or fabricated input claims')
check('All original fields and values unchanged',all(all(r.get(k)==v for k,v in B[r['Record_ID']].items()) for r in rows),'Phase7status is an additional field, not a monetary edit')
check('Canonical49bank identities',set(BM)=={f'SB-{i:03d}' for i in range(1,50)},'No extra bank')
check('Four regulatory classification conflicts retained',{r['Bank_ID'] for r in banks if r['Classification_Result']!='MATCH'}=={'SB-002','SB-004','SB-016','SB-027'},'No canonical reclassification silently applied')
check('Bankclass evidence dated honestly',all(r['Archive_Access_Date']=='2026-11-27' and r['Fresh_BSP_GET']=='403_UNAVAILABLE' for r in banks),'Archived official evidence is not represented as a fresh HTTPsuccess')
check('ProductIDs unique',len(PM)==len(products),'No duplicate IDs introduced')
check('All product-bank FKs valid',all(p['Bank_ID'] in BM for p in products),'Parent identities preserved')
check('Every claim-bank-product FK valid',all(r['Bank_ID'] in BM and (not r['Product_ID'] or PM[r['Product_ID']]['Bank_ID']==r['Bank_ID']) for r in rows),'No cross-bank mapping')
check('No bank-scoped claim forced to product',all(r['Product_ID']==B[r['Record_ID']]['Product_ID'] for r in rows),'Uncertain mappings unchanged')
verified=[r for r in rows if r['Phase7_Status']=='VERIFIED']
check('No verified label from populated fields alone',all(ev[r['Record_ID']]['Adequate_Traceable_Support'] for r in verified),'All explicit support gates required')
check('Source line labels not numeric evidence',18 not in numbers('C18: Interest rate 3.125% p.a.') and 3.125 in numbers('C18: Interest rate 3.125% p.a.'),'Printed extraction line numbers do not verify amounts/rates')
check('Rate numeric token boundaries respected',not value_support({'Raw_Value':'0.125%','Numeric_Value':.125,'Attribute':'INTEREST_RATE'},'Published rate is 10.125% per annum')[0],'A shorter percentage cannot match inside a larger number')
check('Verified has official subject domain and archivehash',all(ev[r['Record_ID']]['Official_Domain_Recognized'] and ev[r['Record_ID']]['Archive_Hash_Valid'] for r in verified),'No generic URL-presence shortcut')
check('Verified bounded locators resolve',all(ev[r['Record_ID']]['Locator_Resolved'] for r in verified),'File/page/table/JSONfield context, not merely a source pointer')
check('Verified product identity evidence',all(ev[r['Record_ID']]['Product_Identity_Supported'] for r in verified),'Or legitimate regulator/bank-level scope')
check('Rate period explicitly supported for verified rates',all(ev[r['Record_ID']]['Rate_Period_Supported'] for r in verified if r['Attribute']=='INTEREST_RATE'),'No annualization from an unlabelled percentage')
check('No PDFmatrix auto-verification',not any(ev[r['Record_ID']]['Value_Support']=='PDF_MATRIX_COLUMN_ALIGNMENT_REQUIRES_REVIEW' for r in verified),'Unresolved visual alignment remains review work')
digests=[]
for r in verified:
 context,resolved,kind=locate(r)
 if not resolved or hashlib.sha256(context.encode()).hexdigest()!=ev[r['Record_ID']]['Context_SHA256']:digests.append(r['Record_ID'])
check('Verified context digests reproduce',not digests,'Actual bounded source contexts re-read and compared')
check('No unverified value automatically promoted',all(r['Phase6_State']=='VERIFIED' for r in verified),'Conservative reassessment; other states not upgraded from shape/population')
check('Expired records remain historical',all(r['Phase7_Status']=='HISTORICAL' for r in rows if r['Expiration_Date'] and len(r['Expiration_Date'])==10 and r['Expiration_Date']<'2026-11-29'),'Explicit dates only')
check('Different disclosure states retained',{'VERIFIED','UNRESOLVED','CONFLICTING','HISTORICAL','NOT_APPLICABLE','NOT_PUBLICLY_DISCLOSED'}<=set(r['Phase7_Status'] for r in rows),'Unavailable service conditions are separately reviewed')
check('No operational import approved',all(r['Import_Readiness']=='STAGING_ONLY_NOT_OPERATIONALLY_APPROVED' for r in rows),'Research verification does not satisfy controlled operational approval')
issues=rd(C/'Issues_Reinvestigated.json');cohorts=Counter(r['Cohort'] for r in issues)
check('Every prior issue cohort reassessed',dict(cohorts)=={'PHASE2_TO6_PRIOR_REGISTER':246,'PHASE1_FINDINGS':13410,'UNMAPPED_PRODUCT_RECORDS':160,'PHASE6_CONFLICT_GROUPS':11,'PRODUCT_DUPLICATE_GROUP':1,'PHASE1_RATE_CONFLICT_GROUPS':4},'Overlapping cohorts retained and counted separately')
check('Issue review keys unique',len({(r['Cohort'],r['Issue_ID']) for r in issues})==len(issues),'No duplicate review entry hides an outstanding item')
check('No blanket closure',any(r['Reassessment'].startswith('REASSESSED_UNRESOLVED') for r in issues),'Unresolved information explicitly remains unresolved')
check('Jumpstart variants supported',rd(C/'Duplicate_Reinvestigation.json')[0]['Result']=='DISTINCT_PUBLISHED_SECTIONS_RETAINED','Different official headings/instruments/balances; no merge')
gap=rd(C/'Missing_Product_Candidates.json')[0]
check('NewUNOeasygap not fabricated ID',gap['Official_Name']=='#UNOeasy' and gap['Existing_Product_ID'] is None,'Official FAQ discovery recorded as coverage gap')
metrics=rd(C/'Completeness_D012_D018.json');cells=rd(C/'Field_Completeness_Cells.json')
check('All seven requirements profiled',{r['Requirement'] for r in metrics}=={f'D{i:03d}' for i in range(12,19)},'D013 has separate category and named-detail profiles')
for m in metrics:
 cc=[r for r in cells if r['Dataset']==m['Dataset']]
 check('Completeness arithmetic: '+m['Dataset'],
 len(cc)==m['Phase7_Profile_Denominator'] and sum(r['Substantive'] for r in cc)==m['Phase7_Substantive_Cells'] and
 sum(r['Source_Supported'] for r in cc)==m['Phase7_Source_Supported_Cells'] and
 m['Phase7_Source_Supported_Cells']<=m['Phase7_Substantive_Cells']<=len(cc),
 'Explicit numerators/denominators; support and presence separate')
# Independent replay of the Phase1 classifier against the unchanged original workbook.
tree=ast.parse((ROOT/'datasets/05_Validation_Reports/Phase_01_Audit/audit_workbook.py').read_text(encoding='utf-8'))
defs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['text','urls','clean_url','state','known']]
ns={'re':re,'math':math,'urllib':urllib};exec(compile(ast.Module(body=defs,type_ignores=[]),'phase1','exec'),ns)
w=load_workbook(ROOT/'datasets/05_Validation_Reports/Phase_01_Audit/PHASE_01_DATASET_AUDIT.xlsx',read_only=True,data_only=True)
rm=list(w['Read_Me'].values);profile=json.loads(next(v for k,v in rm[1:] if k=='Primary profiles'))
summary=list(w['Completion_Summary'].values);head=summary[0];baseline=[dict(zip(head,r)) for r in summary[1:]];w.close()
w=load_workbook(ROOT/'datasets/E_Services & products.xlsx',read_only=True,data_only=True)
replay=[]
for base in baseline:
 title=base['Dataset'];it=iter(w[title].values);head=next(it)
 rs=[dict(zip(head,r)) for r in it if any(v is not None for v in r)]
 num=sum(ns['known'](r.get(f),f) for r in rs for f in profile[title])
 replay.append(num==base['Substantive_Cells'] and len(rs)*len(profile[title])==base['Profile_Cell_Denominator'])
w.close();check('Phase1baseline exactly reproduced',all(replay),'Same saved field profiles and substantive-cell classifier')
cohort=rd(C/'Original_Cohort_Mapping.json')
check('Original mapping denominators preserved',[(r['Fixed_Original_Denominator'],r['Phase1_Structural_Links']) for r in cohort]==[(362,27),(96,32)],'No new record-universe comparison disguised as fixed-cohort improvement')
dbtests=rd(C/'Isolated_DB_Tests.json')
check('Isolated logical database tests pass',all(r['Result']=='PASS' for r in dbtests) and len(dbtests)==4,'SQLite in memory; not liveMySQL certification')
check('Database compatibility limitations explicit',any(r['Result']=='NOT_EXECUTED' for r in rd(C/'Database_Compatibility.json')) and any(r['Result']=='NOT_OPERATIONALLY_IMPORT_READY' for r in rd(C/'Database_Compatibility.json')),'No direct-import promise or invented validity/reviewer')
src=rd(ROOT/'datasets/01_Official_Sources'/TAG/'SOURCE_MANIFEST.json')
check('Fresh attempts and failures archived',len(src)==48 and any(r.get('HTTP_Status')==403 for r in src),'46issue URLs plus2BSPrequests; HTTP200notverification')
print('Checking preserved input baseline',flush=True)
baseline=rd(OUT/'INPUT_BASELINE.json')
def integrity(item):
 path,b=item;p=ROOT/path;h=sha(p) if p.is_file() else None
 return {'File':path,'Before_SHA256':b['SHA256'],'After_SHA256':h,'Result':'UNCHANGED' if h==b['SHA256'] else 'CHANGED_OR_MISSING'}
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:integ=list(pool.map(integrity,baseline.items()))
(OUT/'INPUT_INTEGRITY_RESULTS.json').write_text(json.dumps(integ,indent=2),encoding='utf-8')
check('All original input bytes preserved',all(r['Result']=='UNCHANGED' for r in integ),f'{len(integ)} prior dataset/schema/public-reference files')
# Verify every CSV and workbook cell; no hidden truncation or formulas.
csv.field_size_limit(20_000_000);csvbad=[]
for p in C.glob('*.csv'):
 content=p.read_bytes();content.decode('utf-8',errors='strict')
 if content.startswith(b'\xef\xbb\xbf'):csvbad.append(p.name+'BOM')
 expect=rd(p.with_suffix('.json'))
 with p.open(encoding='utf-8',newline='') as f:actual=list(csv.DictReader(f))
 if len(actual)!=len(expect):csvbad.append(p.name+'rowcount');continue
 for i,r in enumerate(expect):
  for k,v in r.items():
   val='' if v is None else json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list,tuple)) else str(v)
   if actual[i].get(k)!=val:csvbad.append(p.name+':'+str(i)+':'+k);break
check('All UTF8CSV values round-trip',not csvbad,str(csvbad[:8]) if csvbad else 'No BOM, missing rows or lost values')
xf=OUT/'PHASE_07_VALIDATION.xlsx'
with zipfile.ZipFile(xf) as z:check('Workbook ZIPintegrity',z.testzip() is None,'Readable XLSXpackage')
parts=defaultdict(list)
for r in rd(C/'Long_Text.json'):parts[r['Text_ID']].append((r['Part'],r['Value']))
full={k:''.join(v for _,v in sorted(a)) for k,a in parts.items()}
w=load_workbook(xf,read_only=True,data_only=False);counts=rd(OUT/'WORKBOOK_TABLE_COUNTS.json');loss=[];formulas=0
for title,count in counts.items():
 it=iter(w[title]);head=[c.value for c in next(it)];expected=rd(C/(title+'.json'))
 if w[title].max_row!=len(expected)+1:loss.append((title,'rowcount'));continue
 for i,(ar,ex) in enumerate(zip(it,expected),2):
  for cell,k in zip(ar,head):
   formulas+=cell.data_type=='f';val=cell.value
   if isinstance(val,str):val=full.get(val,val)
   target=ex.get(k)
   if isinstance(target,(dict,list,tuple)):target=json.dumps(target,ensure_ascii=False)
   if target=='':target=None
   if val!=target:
    if isinstance(val,(float,int)) and not isinstance(val,bool) and isinstance(target,(float,int)) and not isinstance(target,bool) and math.isclose(val,target,rel_tol=1e-14,abs_tol=1e-15):continue
    loss.append((title,i,k))
w.close()
check('Every workbookcell matches JSON',not loss,str(loss[:8]) if loss else 'Exact text/Unicode; numerical fractions within Excelfloatingpointprecision1e-14relative')
check('No executable formulas',formulas==0,'Source values literal')
(OUT/'VALIDATION_RESULTS.json').write_text(json.dumps(tests,indent=2),encoding='utf-8')
with (OUT/'VALIDATION_RESULTS.csv').open('w',encoding='utf-8',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=['Test','Result','Detail'],lineterminator='\n');writer.writeheader();writer.writerows(tests)
print(json.dumps({'Checks':len(tests),'Failures':[r for r in tests if r['Result']!='PASS']},indent=2),flush=True)
assert all(r['Result']=='PASS' for r in tests),'Validation failed; actual results retained'
w=load_workbook(xf)
if 'Validation_Results' in w.sheetnames:del w['Validation_Results']
ws=w.create_sheet('Validation_Results');ws.append(['Test','Result','Detail'])
for r in tests:ws.append([r['Test'],r['Result'],r['Detail']])
ws.freeze_panes='A2';ws.auto_filter.ref=ws.dimensions
ws.column_dimensions['A'].width=60;ws.column_dimensions['B'].width=12;ws.column_dimensions['C'].width=110
w.save(xf);w.close()
with zipfile.ZipFile(xf) as z:assert z.testzip() is None

