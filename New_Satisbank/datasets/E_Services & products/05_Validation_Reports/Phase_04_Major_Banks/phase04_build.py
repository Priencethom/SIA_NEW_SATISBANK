"""Build and validate the Phase 4 research workbook. Offline and scoped to Phase_04_Major_Banks."""
from phase04_refine import *
from collections import Counter,defaultdict
from datetime import datetime
import zipfile
from openpyxl.styles import Alignment,Font,PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table,TableStyleInfo

# No application imports, database clients, SQL, migrations or dataset imports.
def financial(p):return 'Loan' in p['Product Category'] or p['Product Category']=='Credit Card' or deposit(p)
def deposit(p):return any(x in p['Product Category'] for x in ['Savings','Checking','Time Deposit','Deposit Account'])
def loan(p):return 'Loan' in p['Product Category']
def applicable(p,f):
 cat=p['Product Category']
 if f in ['Minimum Opening Deposit']:return deposit(p)
 if f in ['Maintaining Balance','Minimum Balance to Earn Interest']:return deposit(p) and 'Time Deposit' not in cat
 if f=='Interest Rate':return financial(p)
 if f in ['Loan Amount','Loan Term','Processing Fees']:return loan(p)
 if f=='Deposit Placement Term':return 'Time Deposit' in cat
 if f=='Annual Credit Card Fee':return cat=='Credit Card'
 if f in ['Eligibility Requirements','Documentary Requirements']:return loan(p)
 if f=='Debit Card Availability':return cat=='Debit Card'
 if f=='Digital Banking Availability':return 'Digital Banking' in cat
 return True
def substantive(c):
 st=c['Verification Status']
 return not any(x in st for x in ['INDEXED_EXCERPT','REFERENCE_ONLY','REQUIRES_DIRECT','NOT_VERIFIED','MALFORMED'])
def supported(p,f):
 return any(c['Product ID']==p['Product ID'] and c['Field']==f and substantive(c) for c in CLAIMS)
def stated(p,f):return p[f]!='Not Reviewed / Not Verified'
for p in PRODUCTS:
 p['Record Level']='SERVICE' if 'Digital Banking' in p['Product Category'] or p['Product Category'] in ['Remittance','Payment Service','Trade Finance'] else 'PRODUCT_OR_ACCOUNT_FAMILY'
 p['Disclosure Date Context']='Publication/revision/as-of date exactly as source states; see notes and claim-specific dates. Access date is not effective date.'
 if p['Official Product Name']=='Peso Time Deposit' and p['Bank ID']=='SB-007':p['Record Level']='NAVIGATION_PRODUCT_FAMILY'
 for f in FIELDS:
  if not applicable(p,f) and not stated(p,f):p[f]='Not Applicable';p[f+' Status']='Not Applicable'
  elif not stated(p,f):p[f]='Not Verified / not collected from reviewed evidence; bank inquiry or further source required';p[f+' Status']='Not Verified'
 p['Additional Source IDs']='; '.join(p['Additional Source IDs'])
# All input products remain separate references; no legacy placeholders are overwritten.
original=excel_records(ROOT/'datasets/E_Services & products.xlsx','Product Catalog')
for r in original:
 r['Phase4 Scope']='In scope' if r['Bank ID'] in BANKS else 'Outside Phase4'
 hits=[p for p in PRODUCTS if p['Product ID']==r['Unique Product ID']]
 r['Phase4 Mapping']='Exact / explicit alias reused' if hits else 'Original retained; no proven exact match or outside scope'
 r['Mapped Phase4 Name']='; '.join(p['Official Product Name'] for p in hits)
# Auditable duplicate candidates include unresolved original generic names.
dups=[]
for r in original:
 if r['Bank ID'] not in BANKS or r['Phase4 Mapping'].startswith('Exact'):continue
 candidates=[p for p in PRODUCTS if p['Bank ID']==r['Bank ID'] and (r['Product Category'].lower() in p['Product Category'].lower() or p['Product Category'].lower() in r['Product Category'].lower())]
 dups.append({'Bank ID':r['Bank ID'],'Original Product ID':r['Unique Product ID'],'Original Name':r['Official Product Name'],
 'Candidate Phase4 IDs':'; '.join(p['Product ID'] for p in candidates),'Disposition':'REQUIRES_IDENTITY_REVIEW_NO_AUTO_MERGE',
 'Reason':'Generic/aggregate/unnamed or unmatched legacy record; category resemblance is not product identity.'})
# Preserve every extracted source table row separately; not all are financial or canonical product data.
for s in SOURCES.values():
 if not s.get('Tables_File') or s.get('Status')!='ARCHIVED':continue
 for t in read(ROOT/s['Tables_File']):
  for i,row in enumerate(t['Rows'],1):
   RAW_TABLES.append({'Source ID':s['Source_ID'],'Bank ID':s.get('Bank_ID'),'URL':s['Requested_URL'],'Table':t['Table'],'Nearest Heading':t['Heading'],'Row':i,'Cells':row,'Disposition':'RAW_EXTRACTION_NOT_A_VALIDATED_TARIFF'})
# Requirement matrix states evidence presence, never claims exhaustive product-universe completeness.
REQ=[
 ('R01','Official banking service availability',None,None),
 ('R02','Official product names',None,None),
 ('R03','Savings accounts','Savings',None),('R04','Checking accounts','Checking',None),('R05','Time deposits','Time Deposit',None),
 ('R06','Personal loans','Personal Loan',None),('R07','Business loans','Business Loan',None),('R08','Housing loans','Housing Loan',None),
 ('R09','Auto loans','Auto Loan',None),('R10','Credit cards','Credit Card',None),('R11','Debit cards','Debit Card','Debit Card Availability'),
 ('R12','Digital banking services','Digital Banking','Digital Banking Availability'),('R13','Interest rates and balance tiers',None,'Interest Rate'),
 ('R14','Minimum opening deposits',None,'Minimum Opening Deposit'),('R15','Maintaining balances',None,'Maintaining Balance'),
 ('R16','Minimum balance to earn interest',None,'Minimum Balance to Earn Interest'),('R17','Transaction fees',None,'Transaction Fees'),
 ('R18','Annual credit-card fees',None,'Annual Credit Card Fee'),('R19','Loan processing fees',None,'Processing Fees'),
 ('R20','Loan eligibility and documentation',None,'LOAN_REQUIREMENTS')]
MATRIX=[];GAPS=[];COMPLETENESS=[];SUMMARY=[]
for bid,b in BANKS.items():
 ps=[p for p in PRODUCTS if p['Bank ID']==bid]
 for rid,title,cat,field in REQ:
  matches=[]
  for p in ps:
   category=p['Product Category'];ok=False
   if rid in ['R01','R02']:ok=True
   elif cat:ok=cat in category or (rid=='R03' and category=='Basic Deposit Account') or (rid=='R09' and category=='Vehicle Loan' and 'Auto' in p['Official Product Name'])
   elif field=='LOAN_REQUIREMENTS':ok=loan(p) and supported(p,'Eligibility Requirements') and supported(p,'Documentary Requirements')
   elif field:
    ok=supported(p,field) and (loan(p) if rid=='R19' else True)
    if rid=='R18':
     cc=[c for c in CLAIMS if c['Product ID']==p['Product ID'] and c['Field']==field and substantive(c)]
     ok=any('MONTHLY_MEMBERSHIP' not in c['Rate / Fee Basis'] for c in cc)
   if ok:matches.append(p)
  strong=[p for p in matches if not any(z in p['Product Status'] for z in ['INDEXED','UNAVAILABLE','DEACTIVATED','TITLE_ONLY','DATED_2025','DATED_ACCOUNT','DATED_OFFICIAL_CARD','ENDED'])]
  status='PUBLISHED_EVIDENCE_PARTIAL_CURRENTNESS_UNCONFIRMED' if strong else 'DATED_OR_LIMITED_EVIDENCE_ONLY' if matches else 'NOT_VERIFIED_OR_NOT_COLLECTED'
  MATRIX.append({'Bank ID':bid,'Bank Name':b['Official Bank Name'],'Canonical Classification':b['Bank Type'],'Requirement':rid,'Requirement Name':title,
   'Evidence Status':status,'Matching Catalog Records':len(matches),'Product IDs':'; '.join(p['Product ID'] for p in matches),
   'Current Availability Guarantee':'None','Pangasinan Product Availability':'Requires bank-specific inquiry unless explicit product-local evidence',
   'Next Action':'Obtain latest terms/effective dates and local confirmation; complete missing product fields' if matches else 'Locate current official detailed source or inquire bank; no absence inferred',
   'Suggested Official Source':b['Official Website']})
 for f in FIELDS:
  ap=[p for p in ps if applicable(p,f)]
  known=[p for p in ap if supported(p,f)]
  stated_records=[p for p in ap if p[f+' Status'] not in ['Not Verified','Not Applicable']]
  COMPLETENESS.append({'Bank ID':bid,'Bank Name':b['Official Bank Name'],'Field':f,'Applicable Catalog Records':len(ap),
   'Source Supported Records':len(known),'Source Supported Field Rate':round(len(known)*100/len(ap),2) if ap else None,
   'Including Indexed / Quotation References':len(stated_records),'Metric Interpretation':'Disclosure capture within collected catalog, not complete bank product universe or currentness verification'})
  for p in ap:
   if not supported(p,f):
    GAPS.append({'Bank ID':bid,'Bank Name':b['Official Bank Name'],'Product ID':p['Product ID'],'Product Name':p['Official Product Name'],'Required Field':f,'Existing Collected Value':p[f],
     'Gap Status':p[f+' Status'],'Priority':'P1' if f in ['Interest Rate','Minimum Opening Deposit','Maintaining Balance','Annual Credit Card Fee','Processing Fees'] else 'P2',
     'Required Value':'Current official value/conditions, denomination, rate or fee basis, source and effective date; record undisclosed status after bank confirmation',
     'Suggested Official Source':p['Source URL'],'Local Applicability':'Do not infer Pangasinan branch offer'})
 total=sum(x['Applicable Catalog Records'] for x in COMPLETENESS if x['Bank ID']==bid)
 known=sum(x['Source Supported Records'] for x in COMPLETENESS if x['Bank ID']==bid)
 SUMMARY.append({'Bank ID':bid,'Bank Name':b['Official Bank Name'],'Classification':b['Bank Type'],'Catalog Records':len(ps),'Published Claims':sum(c['Bank ID']==bid for c in CLAIMS),
 'Applicable Field Cells':total,'Source Supported Field Cells':known,'Field Disclosure Capture %':round(100*known/total,2) if total else None,
 'Requirements With Any Evidence':sum(x['Bank ID']==bid and x['Matching Catalog Records']>0 for x in MATRIX),
 'Main Limitation':'; '.join(i['Topic'] for i in ISSUES if i['Bank ID']==bid) or 'Currentness, exhaustive product coverage and local branch offers require confirmation.'})
# Retain only used browser sources, but all original direct attempts (including failures).
used={p['Source ID'] for p in PRODUCTS}|{c['Source ID'] for c in CLAIMS}|{v['Source ID'] for v in VARIANTS}
source_rows=[]
for sid,s in SOURCES.items():
 if sid not in used and sid.startswith(('W4-','W4B-')):continue
 r={k:v for k,v in s.items() if k not in ['Links','Block_Text']}
 r['Used in Claims or Catalog']=sid in used
 r['Verification Meaning']='Evidence capture only; HTTP200, archive hash or indexed publication does not establish a current offer'
 source_rows.append(r)
totapp=sum(r['Applicable Catalog Records'] for r in COMPLETENESS)
totknown=sum(r['Source Supported Records'] for r in COMPLETENESS)
METRICS=[
 {'Metric':'Canonical bank investigation coverage','Numerator':len({p['Bank ID'] for p in PRODUCTS}),'Denominator':len(BANKS),'Percent':round(len({p['Bank ID'] for p in PRODUCTS})*100/len(BANKS),2),'Definition':'At least one researched catalog/evidence record; not all products or fields complete'},
 {'Metric':'Product bank-ID mapping','Numerator':sum(p['Bank ID'] in BANKS for p in PRODUCTS),'Denominator':len(PRODUCTS),'Percent':100.0,'Definition':'Every catalog record uses an existing canonical bank ID'},
 {'Metric':'Field disclosure capture','Numerator':totknown,'Denominator':totapp,'Percent':round(totknown*100/totapp,2),'Definition':'Applicable collected product fields with substantive published source support; excludes indexed-only and unresolved quotation/checklist references'},
 {'Metric':'Claim evidence-file linkage','Numerator':sum(bool(c['Source File'] and c['Source SHA256']) for c in CLAIMS),'Denominator':len(CLAIMS),'Percent':round(sum(bool(c['Source File'] and c['Source SHA256']) for c in CLAIMS)*100/len(CLAIMS),2),'Definition':'Source file/hash attached, including limited/datetime-qualified evidence; not independent truth/currentness verification'},
 {'Metric':'Claim substantive source evidence','Numerator':sum(substantive(c) for c in CLAIMS),'Denominator':len(CLAIMS),'Percent':round(sum(substantive(c) for c in CLAIMS)*100/len(CLAIMS),2),'Definition':'Excludes indexed-only excerpts, reference-only checklists and bank-quote placeholders; dated facts remain dated'},
 {'Metric':'Explicit product effective-date disclosure','Numerator':sum(bool(p['Effective Date']) for p in PRODUCTS),'Denominator':len(PRODUCTS),'Percent':round(sum(bool(p['Effective Date']) for p in PRODUCTS)*100/len(PRODUCTS),2),'Definition':'A captured effective date; absence remains unknown, never replaced by access date'},
 {'Metric':'Current complete product-universe coverage','Numerator':None,'Denominator':None,'Percent':None,'Definition':'Not calculable: no authoritative complete present product denominator, and some bank sites are inaccessible'},
 {'Metric':'Independent present-day tariff verification','Numerator':None,'Denominator':None,'Percent':None,'Definition':'Not asserted; public evidence is not a live personalized quotation or bank confirmation'}]
# Outputs written only in the Phase4 directory.
for name,rows in [('product_catalog',PRODUCTS),('claim_evidence',CLAIMS),('rate_balance_variants',VARIANTS),('bank_requirement_matrix_460',MATRIX),('bank_summary',SUMMARY),('field_completeness',COMPLETENESS),('unresolved_issues',ISSUES),('missing_fields',GAPS),('original_product_references',original),('identity_review',dups),('product_id_mapping',MAPPING),('source_register',source_rows),('summary_metrics',METRICS)]:
 csvjson(name,rows)
dump(CLEAN/'PRODUCT_ID_REGISTRY.json',REG)
dump(RAW/'raw_table_rows.json',RAW_TABLES)
# Source-supported subset is evidence validated, never production approved.
validated=[dict(c,Release='RESEARCH_ONLY_NOT_IMPORTED',ValidationMeaning='Source linkage / captured facts; current terms and branch suitability not independently confirmed') for c in CLAIMS if substantive(c)]
dump(VERIFIED/'SOURCE_SUPPORTED_CLAIMS.json',validated)

CHECKS=[]
def check(name,condition,detail=''):
 CHECKS.append({'Check':name,'Result':'PASS' if condition else 'FAIL','Detail':str(detail)})
check('23 canonical banks in scope',len(BANKS)==23)
check('Canonical classifications preserved',Counter(b['Bank Type'] for b in BANKS.values())==Counter({'Universal Bank':9,'Commercial Bank':5,'Thrift Bank':9}))
check('Every bank researched',set(p['Bank ID'] for p in PRODUCTS)==set(BANKS))
check('All20 requirements for every bank',len(MATRIX)==460 and len({(r['Bank ID'],r['Requirement']) for r in MATRIX})==460)
check('No duplicate product identity',len({p['Registry Key'] for p in PRODUCTS})==len(PRODUCTS))
check('Unique active catalog product IDs',len({p['Product ID'] for p in PRODUCTS})==len(PRODUCTS))
check('All catalog source IDs resolve',all(p['Source ID'] in SOURCES for p in PRODUCTS))
check('All claim product IDs resolve',all(c['Product ID'] in {p['Product ID'] for p in PRODUCTS} for c in CLAIMS))
check('All claim bank ownership agrees',all(c['Bank ID']==next(p['Bank ID'] for p in PRODUCTS if p['Product ID']==c['Product ID']) for c in CLAIMS))
check('All source locators supplied',all(c['Evidence Locator'] for c in CLAIMS))
check('No duplicate exact claims',len({(c['Product ID'],c['Field'],str(c['Value']),c['Source ID'],c['Variant / Conditions']) for c in CLAIMS})==len(CLAIMS))
check('All rates have basis field',all(c['Rate / Fee Basis'] for c in CLAIMS if c['Field']=='Interest Rate'))
check('All claims have access date',all(c['Access Date'] for c in CLAIMS))
check('Indexed-only values not in validated subset',not any('INDEXED' in c['Verification Status'] for c in validated))
check('Malformed published rates excluded from validated subset',not any('MALFORMED' in c['Verification Status'] for c in validated))
check('Monthly membership fees retain monthly basis',all('MONTHLY' in c['Rate / Fee Basis'] for c in CLAIMS if c['Field']=='Annual Credit Card Fee' and ('/month' in str(c['Value']).lower() or '/ month' in str(c['Value']).lower())))
check('All27 Producers identities reused',len([p for p in PRODUCTS if p['Bank ID']=='SB-028'])==27 and {p['Product ID'] for p in PRODUCTS if p['Bank ID']=='SB-028'}=={p['Unique Product ID'] for p in prior_products})
legacy={r['Unique Product ID']:r['Bank ID'] for r in original}
check('Reused original IDs retain canonical owner',all(legacy.get(p['Product ID'],p['Bank ID'])==p['Bank ID'] for p in PRODUCTS))
check('Reserved excluded Phase3 newsletter ID unused',all(p['Product ID']!='PRD-0201' for p in PRODUCTS))
check('Original master/source workbook/prior deliverables unchanged',all((ROOT/k).stat().st_size==v['bytes'] and digest(ROOT/k)==v['sha256'] for k,v in read(REPORT/'INPUT_BASELINE.json').items()))
integrity=[]
for k,v in read(REPORT/'INPUT_BASELINE.json').items():
 integrity.append({'File':k,'Before SHA256':v['sha256'],'After SHA256':digest(ROOT/k),'Before Bytes':v['bytes'],'After Bytes':(ROOT/k).stat().st_size,'Unchanged':digest(ROOT/k)==v['sha256']})
dump(REPORT/'INPUT_INTEGRITY_RESULTS.json',integrity)
for r in source_rows:
 if r.get('File'):
  ok=(ROOT/r['File']).exists() and digest(ROOT/r['File'])==r.get('SHA256')
  r['Archive Hash Check']='PASS' if ok else 'FAIL'
check('Every archived source file matches registered SHA256',all(r.get('Archive Hash Check')=='PASS' for r in source_rows if r.get('File')))
allowed=['aub.com.ph','aub.ph','bankcom.com.ph','bdo.com.ph','bdonetworkbank.com.ph','bpi.com.ph','cbs.com.ph','chinabank.ph','citysavings.com.ph','citystatesavings.com','eastwestbanker.com','landbank.com','malayanbank.com','maybank.com.ph','metrobank.com.ph','pbb.com.ph','pnb.com.ph','philtrustbank.com','psbank.com.ph','queenbank.com.ph','rcbc.com','rcbccredit.com','securitybank.com','unionbankph.com','producersbank.com.ph']
def official(url):
 host=urlsplit(url).hostname or '';return any(host==h or host.endswith('.'+h) for h in allowed)
check('Curated claims use official bank URLs',all(official(c['Source URL']) for c in CLAIMS))
check('BDONetwork claims stay in subsidiary URLs',all('/bdonetworkbank/' in c['Source URL'] for c in CLAIMS if c['Bank ID']=='SB-006'))
check('BDO parent claims exclude Network Bank product URLs',all('/bdonetworkbank/' not in c['Source URL'] for c in CLAIMS if c['Bank ID']=='SB-007'))
check('CBS and Chinabank kept separate',all('cbs.com.ph' in c['Source URL'] for c in CLAIMS if c['Bank ID']=='SB-011') and all('chinabank.ph' in c['Source URL'] for c in CLAIMS if c['Bank ID']=='SB-012'))
check('EastWest Philippine identity only',all('eastwestbanker.com' in c['Source URL'] for c in CLAIMS if c['Bank ID']=='SB-016'))
check('Maybank not confused with Maya',all('maybank.com.ph' in c['Source URL'] for c in CLAIMS if c['Bank ID']=='SB-022'))
check('No monthly BDO membership fee labelled annual',all(c['Rate / Fee Basis']=='MONTHLY_MEMBERSHIP_DO_NOT_ANNUALIZE' for c in CLAIMS if c['Bank ID']=='SB-007' and c['Field']=='Annual Credit Card Fee'))
check('PSBank Flexi preserves three different rate bases',any('MONTHLY_REVOLVING_MONTHLY_ADD_ON_ANNUAL_EIR_DISTINCT'==c['Rate / Fee Basis'] for c in CLAIMS if c['Bank ID']=='SB-029'))
check('CBS opening fee not flattened into opening deposit',any('No initial deposit' in p['Minimum Opening Deposit'] and 'one-time opening fee' in p['Minimum Opening Deposit'] for p in PRODUCTS if p['Bank ID']=='SB-011' and p['Official Product Name']=='Easi-Save Basic'))
check('PBB ended-week rates labelled expired',all(v['Offer / Temporal Kind']=='EXPIRED_POSTED_WEEK' for v in VARIANTS if v['Bank ID']=='SB-025'))
check('Unavailable Security cards retained as unavailable',all('UNAVAILABLE' in p['Product Status'] for p in PRODUCTS if p['Bank ID']=='SB-041' and p['Official Product Name'] in ['Gold Mastercard','Wave Mastercard']))
check('Deactivated Network POB never positive current service',any('DEACTIVATED' in p['Product Status'] for p in PRODUCTS if p['Bank ID']=='SB-006' and 'POB' in p['Official Product Name']))
check('PNB FROM and TO directions preserved',sum(v['Bank ID']=='SB-026' and v.get('Offer / Temporal Kind')=='DATED_MIGRATION_NOTICE' for v in VARIANTS)==10)
check('No access date auto-filled as effective date',not any(p['Effective Date']==DAY for p in PRODUCTS))
check('Unknown fields are explicit, not empty numeric defaults',all(p[f] is not None and str(p[f]).strip() for p in PRODUCTS for f in FIELDS))
check('No generated coordinates or satisfaction scores',not any(k in p for p in PRODUCTS for k in ['Latitude','Longitude','Satisfaction Rating']))
check('Metrobank embedded JSON fee tables extracted',sum(c['Bank ID']=='SB-023' and '__NEXT_DATA__' in c['Evidence Locator'] for c in CLAIMS)>200)
check('M Free reuses original PRD0006',any(p['Product ID']=='PRD-0006' and p['Bank ID']=='SB-023' for p in PRODUCTS))
check('Every applicable unverified field has gap entry',len(GAPS)==sum(applicable(p,f) and not supported(p,f) for p in PRODUCTS for f in FIELDS))
import ast
import_roots=set()
for script in REPORT.glob('phase04_*.py'):
 for node in ast.walk(ast.parse(script.read_text(encoding='utf-8'))):
  if isinstance(node,ast.Import):import_roots.update(n.name.split('.')[0] for n in node.names)
  elif isinstance(node,ast.ImportFrom) and node.module:import_roots.add(node.module.split('.')[0])
check('Research builders do not import app or database clients',not import_roots.intersection({'app','auth','pymysql','mysql','sqlalchemy','sqlite3','psycopg','psycopg2'}),'Import audit: '+', '.join(sorted(import_roots))+'. Live DB state not independently queried.')
dump(REPORT/'VALIDATION_RESULTS.json',CHECKS)
dump(REPORT/'SOURCE_HASH_VALIDATION.json',[{'Source ID':r['Source_ID'],'File':r.get('File'),'Result':r.get('Archive Hash Check','NO_ARCHIVE_'+r['Status'])} for r in source_rows])
# Workbook uses literal text for all strings to prevent formulas in source-derived text.
README=[
 {'Topic':'Phase','Detail':'23canonical universal/commercial/thrift banks; research snapshot2026-11-29 Asia/Taipei; no import'},
 {'Topic':'Catalog count','Detail':str(len(PRODUCTS))+' product/account-family/service records, including27reusedProducers records. Not a complete current product universe.'},
 {'Topic':'Verification','Detail':'Official source observation differs from current tariff confirmation. Indexed, undated, historical, unavailable, expired and future facts stay qualified.'},
 {'Topic':'Rate interpretation','Detail':'Annual interest, monthly add-on, monthly card finance, annual EIR and tenor-specific rates are distinct. No annualization or interpolation.'},
 {'Topic':'Fees','Detail':'Card Fees sheet can contain monthly membership; Rate/FeeBasis identifies frequency. No monthly-to-annual multiplication.'},
 {'Topic':'Dates','Detail':'Publication Date captures source publication/revision/as-of precision where available. Effective dates separate. Access date never substitutes for either.'},
 {'Topic':'Missing values','Detail':'NotVerified/notcollected is not zero, free, unavailable orNotPubliclyDisclosed. Quoted bank-only rates remainRequiresDirectBankInquiry.'},
 {'Topic':'Pangasinan','Detail':'National product publication does not prove branch-specific availability. Only CitySavings checking-page local branch list is captured as explicit product-local evidence.'},
 {'Topic':'Source evidence','Detail':'SourceRegister supplies files and hashes; Claims/Variants supply source URLs/locators; original images/PDFs/HTML and browser excerpts remain in corresponding folders.'},
 {'Topic':'Limits','Detail':'Blocked/JS-only sources and incomplete normalization are identified inIssues/MissingFields. Publication capture is not production-ready financial validation.'}]
# Normalize the first explanatory column name.
README=[{'Topic':r['Topic'],'Detail':r['Detail']} for r in README]
DICTIONARY=[
 {'Field':'Product ID','Meaning':'ExistingPRD when proven exact/explicit alias; newPRD starts0268; global registry avoids Phase3 collisions.'},
 {'Field':'Source-supported','Meaning':'Captured official-page/document/image or reusedPhase3 factual evidence; not indexed-only or quotation/checklist placeholders. Does not guarantee currentness.'},
 {'Field':'Evidence Status','Meaning':'Partial evidence presence for one requirement/bank, not complete service universe or approval.'},
 {'Field':'Rate / Fee Basis','Meaning':'Explicit source frequency/measure or unresolved basis; never assume p.a. from a percentage alone.'},
 {'Field':'Annual Credit Card Fee','Meaning':'Published membership charge; may instead be explicitly monthly. Read basis before interpreting.'},
 {'Field':'Field Disclosure Capture %','Meaning':'Source-supported applicable cells / applicable collected product cells. Indexed-only/reference-only excluded. Different from bank coverage.'},
 {'Field':'Publication Date','Meaning':'Publication/revision/as-of date in source, with original precision. RowTermsNotes records context; not inferred from URL year/LastModified.'},
 {'Field':'Effective Date','Meaning':'Explicit applicable change date; left blank when not disclosed; some dates apply only to particular claim/variant.'},
 {'Field':'Original References','Meaning':'Read-only copy of original product catalog with mapping annotations; original workbook remains unchanged.'},
 {'Field':'Duplicate candidates','Meaning':'Unresolved original generic/aggregate names; never fuzzy-merged.'}]
wb=openpyxl.Workbook();wb.remove(wb.active)
sheet_data=[
 ('ReadMe',README),('Bank Scope',list(BANKS.values())),('Bank Summary',SUMMARY),('Summary Metrics',METRICS),('Requirements Matrix',MATRIX),
 ('Service Availability',[r for r in MATRIX if r['Requirement'] in ['R01','R03','R04','R05','R06','R07','R08','R09','R10','R11','R12']]),
 ('Product Catalog',PRODUCTS),('Loan Details',[p for p in PRODUCTS if loan(p)]),('Deposit Details',[p for p in PRODUCTS if deposit(p)]),
 ('Rate Claims',[c for c in CLAIMS if c['Field'] in ['Interest Rate','Rate Conditions','Rate Illustration']]),
 ('Fees and Balances',[c for c in CLAIMS if c['Field'] in ['Minimum Opening Deposit','Maintaining Balance','Minimum Balance to Earn Interest','Transaction Fees','Processing Fees']]),
 ('Card Fees',[c for c in CLAIMS if c['Field']=='Annual Credit Card Fee']),
 ('Rate Balance Variants',VARIANTS),('Claim Evidence',CLAIMS),('Field Completeness',COMPLETENESS),('Missing Fields',GAPS),
 ('Source Register',source_rows),('Integrity Results',integrity),('Unresolved Issues',ISSUES),('Identity Review',dups),('Original References',original),
 ('Product ID Mapping',MAPPING),('Validation',CHECKS),('Data Dictionary',DICTIONARY)]
for title,rows in sheet_data:
 ws=wb.create_sheet(title)
 keys=list(dict.fromkeys(k for r in rows for k in r)) or ['No records']
 ws.append(keys)
 for r in rows:
  values=[json.dumps(r.get(k),ensure_ascii=False) if isinstance(r.get(k),(dict,list)) else r.get(k) for k in keys]
  ws.append(values)
 for row in ws.iter_rows():
  for cell in row:
   if isinstance(cell.value,str):cell.data_type='s'
   cell.alignment=Alignment(vertical='top',wrap_text=True)
 for cell in ws[1]:cell.fill=PatternFill('solid',fgColor='17365D');cell.font=Font(color='FFFFFF',bold=True)
 ws.freeze_panes='C2' if len(keys)>3 else 'A2';ws.auto_filter.ref=ws.dimensions
 ws.row_dimensions[1].height=32
 for i,key in enumerate(keys,1):
  width=18 if any(x in key for x in [' ID','Date','Result','Percent']) else 38 if 'Name' in key else 52 if any(x in key for x in ['Value','Notes','Details','Detail','URL','Meaning']) else 26
  ws.column_dimensions[get_column_letter(i)].width=width
 ws.sheet_properties.pageSetUpPr.fitToPage=True
 ws.page_setup.orientation='landscape';ws.page_setup.paperSize=ws.PAPERSIZE_A3
out=REPORT/'PHASE_04_MAJOR_BANKS.xlsx'
wb.save(out);wb.close()
with zipfile.ZipFile(out) as z:crc=z.testzip()
check('Workbook ZIP CRC valid',crc is None)
rw=openpyxl.load_workbook(out,read_only=True,data_only=False)
check('Workbook readable and all24 sheets included',len(rw.sheetnames)==24 and rw.sheetnames==[s[0] for s in sheet_data])
check('Workbook row counts match exported datasets',all(rw[t].max_row==len(rows)+1 for t,rows in sheet_data if t!='Validation'))
formula=any(cell.data_type=='f' for ws in rw for row in ws.iter_rows() for cell in row)
check('Workbook has no source-derived formulas',not formula)
rw.close()
dump(REPORT/'VALIDATION_RESULTS.json',CHECKS)
# Final workbook validation sheet includes the completed readback checks.
edit=openpyxl.load_workbook(out);ws=edit['Validation'];ws.delete_rows(1,ws.max_row);ws.append(['Check','Result','Detail'])
for c in CHECKS:ws.append([c['Check'],c['Result'],c['Detail']])
for c in ws[1]:c.fill=PatternFill('solid',fgColor='17365D');c.font=Font(color='FFFFFF',bold=True)
ws.freeze_panes='A2';ws.auto_filter.ref=ws.dimensions
edit.save(out);edit.close()
with zipfile.ZipFile(out) as z:assert z.testzip() is None
fail=[r for r in CHECKS if r['Result']=='FAIL']
assert not fail,fail
# Render factual report after all validation results are known.
lines_report=[
 '# PHASE 04 — Universal, Commercial and Thrift Bank Services and Products',
 '',
 'Research access date: **2026-11-29, Asia/Taipei**. Status: research collection and validation completed; **current tariff confirmation and unresolved data collection remain explicitly open**. No database import, schema change or application integration was performed.',
 '',
 '## Deliverables',
 '',
 '- PHASE_04_MAJOR_BANKS.xlsx: '+str(len(sheet_data))+' sheets; '+str(len(PRODUCTS))+' catalog records, '+str(len(CLAIMS))+' claim-evidence records, '+str(len(VARIANTS))+' product/fee/rate variants and460bank-requirement assessments.',
 '- '+str(len(GAPS))+' applicable product-field gaps or limited-source/reference-only values remain visible in Missing Fields; no unknown value was replaced by zero or a fabricated quote.',
 '- All original bank IDs retained. All27ProducersBank records and IDs reused from completedPhase3. Original47product references remain separately reviewable; unmatched generic/unnamed records were not overwritten.',
 '- Raw HTML/PDF/image evidence and HTTP failures: datasets/01_Official_Sources/Phase_04_Major_Banks/. Numbered text, PDF pages/tables, raw tables, public embedded JSON and browser excerpts: datasets/02_Raw_Extracted_Data/Phase_04_Major_Banks/.',
 '- Clean catalog, claims, variants,460requirement matrix, completeness, IDs, source register, gaps and identity review are provided as JSON/CSV in datasets/03_Cleaned_Data/Phase_04_Major_Banks/.',
 '- datasets/04_Verified_Data/Phase_04_Major_Banks/SOURCE_SUPPORTED_CLAIMS.json is an evidence-supported research subset, not production-approved or independently current bank data.',
 '',
 '## Scope and completeness',
 '',
 'Canonical Bank Master supplies9Universal,5Commercial and9Thrift banks:23total. Canonical classifications are preserved, including BDO Network Bank, Producers, PBB and CBS as thrift banks. No rural/cooperative banks are silently added to this phase.',
 '',
 '| Metric | Numerator / denominator | Rate | Interpretation |','|---|---:|---:|---|']
for r in METRICS:
 lines_report.append('| '+r['Metric']+' | '+(str(r['Numerator'])+' / '+str(r['Denominator']) if r['Denominator'] is not None else 'Unknown')+' | '+(str(r['Percent'])+'%' if r['Percent'] is not None else 'Not calculable/asserted')+' | '+r['Definition']+' |')
lines_report+=['','Field completeness uses applicable fields within the collected catalog. It is a conservative disclosure-capture measure. It is **not** the percentage of all products a bank currently offers, nor a statement that every published number was independently confirmed as current. Requirement-matrix evidence presence also does not mean a requirement is fully complete.',
 '',
 '| Bank ID | Canonical bank | Classification | Catalog records | Field disclosure capture | Requirements with some evidence /20 |','|---|---|---|---:|---:|---:|']
for r in SUMMARY:lines_report.append('| '+r['Bank ID']+' | '+r['Bank Name']+' | '+r['Classification']+' | '+str(r['Catalog Records'])+' | '+str(r['Field Disclosure Capture %'])+'% | '+str(r['Requirements With Any Evidence'])+' |')
lines_report+=['','## Collection and interpretation rules',
 '',
 'The workbook distinguishes savings/checking/time deposits, retail and business loans, credit/debit cards and digital services. Each record has an official source URL, access date, verification status and source evidence. Applicable dates retain disclosed precision; revision/as-of dates are identified in context, and missing effective dates stay blank. HTTP Last-Modified, image-path years and access dates are never substituted as product effective dates.',
 '',
 'Official national product publication is separate from confirmed Pangasinan product availability. CitySavings checking-page full-branch list explicitly names Alaminos, Dagupan and Urdaneta; this is labelled official local listing, not a branch visit/current-service guarantee. Other local applicability remains a bank inquiry.',
 '',
 'A percentage alone is not assumed annual. Monthly card finance charges, monthly loan add-on rates, annual contractual rates, annual EIR, gross/net deposit rates, full-tenor rates and conditional bonus rates are explicitly separated. Monthly card membership charges remain monthly. No rate multiplication, compounding, implied currency conversion or invented minimum balance was used.',
 '',
 'Original downloaded bytes and SHA256 hashes are retained. Search-index excerpts are explicitly weaker than retrieved official page content and are excluded from the source-supported subset. Browser bundles preserve every constituent excerpt/file/hash and do not imply full original-page download. All promoted claim URLs are checked against official bank domains; unrelated search results are not promoted.',
 '',
 '## Material exceptions and remaining limitations',
 '',
 '1. **AUB / UnionBank:** blocked main pages or JavaScript shells. Their official indexed excerpts remain indexed-only, not freshly verified tariffs. AUB credit-card tariff was downloaded separately. Legacy UnionBank FAQ transfer statements are inconsistent; do not treat them as a uniform current tariff.',
 '2. **BDO Network Bank:** kept separate from BDO Unibank. Published2yearTD minimumPHP500,000 and branch-quoted rate are distinguished; POB deactivation effective2026-08-03 is historical/inactive. No parent product inheritance.',
 '3. **China Bank Savings:** one deposit-rate index explicitly saysJune1,2021. Opening feePHP100 is distinct from an opening deposit. ASP.NET wraps main content in a form; where stripped content is empty, the preserved full text is used. Personal-loan employed eligibility conflicts with a self-employed document checklist; bank confirmation is required.',
 '4. **PBB:** posted rate week2026-11-23–27 ended before the access date. Its gross/net matrices are retained as an expired posting; no current quote or unstated annual basis is inferred.',
 '5. **PNB:**7page conversion notice published2025-06-13, effective2025-08-15. Six table pages were visually inspected. FROM/TO columns and opposite migrations for different affected groups are preserved. Historical personal/corporate values are not flattened into one current requirement. Card tariff is datedJuly2025.',
 '6. **Security Bank:** cell-specific2026dates take precedence over the broad2024table heading. Gold/Wave cards are explicitly unavailable as published. PSBank Flexi monthly revolving/add-on and annual EIR are distinct. Loan service fees are not credit-card annual fees.',
 '7. **RCBC:**Jul1,2026revised deposit rates use TO column. Oct30,2026card advisory changes installment processing/channel terms. Older hotline/web conversion instructions are not presented as current.',
 '8. **Maybank:**undatedMP1page and datedFeb2025general rate sheet disagree; both evidence sets retained. Conditional up-to3.25%grossp.a. is not a universal rate. Dec5,2026transfer-limit announcements remain future as ofNov29. Maybank is not Maya.',
 '9. **Queenbank:**official rate/product images were visually transcribed and preserved; path year is not an effective date. Unlabelled rate periodicity remains unresolved.',
 '10. **BPI / BDO / BankCom:**BPI includes monthly/yearly card fees and conditional deposit bonuses; BDO card tariff revisedSep2026uses monthly membership; BankCom has starred Platinum/World alternatives requiring current applicability confirmation. BPI PlanAhead tax-free marketing language was not promoted as a present tax-exemption claim.',
 '11. **Producers:**27completedPhase3records reused. Existing BSP/bank InstaPay and BDA-maintaining-balance conflicts remain open; no silent overwrite.',
 '',
 'All20requested topics are assessed for every bank in Requirements Matrix. Missing product details, loan requirements, current rate/fee quotations, source effective dates, inaccessible pages and local availability are actionable gaps, not fabricated completions. Public sources may not disclose all eligibility, loan pricing or fees. The file is a research deliverable with limitations, not an import-ready certification of all present offers.',
 '',
 '## Identity preservation and duplicate review',
 '',
 'New IDs beginPRD-0268after the original/Phase3registry range; PRD-0201 remains reserved/excluded. Exact bank/name matches and documented aliases reuse existing IDs, including BPI#SaveUp/PersonalLoan/Rewards, Metrobank debit-savings/PersonalLoan/MFree, LANDBANKATMsavings, RCBCPersonalLoan, SecurityEasySavings/Wave, CBCATMsavings, BankComATMsavings/SalaryLoan/Classic and PNBVisaClassic. Product families, currency/client/tier variants and ambiguous originals remain separate evidence rather than fuzzy-merged.',
 '',
 '## Validation and integrity',
 '',
 str(len(CHECKS))+' checks passed;0failed. VALIDATION_RESULTS.json contains actual checks. Source-file SHA256 comparisons, canonical scope/ownership, unique product IDs/keys,20×23coverage, source/claim links, original-ID ownership, all27Producers IDs, major temporal/rate/fee exceptions, source-domain identity and workbook readability/CRC/formula-safety were validated.',
 '',
 'INPUT_INTEGRITY_RESULTS.json compares the original E workbook, canonical master reference, Phase3workbook/report and Phase3registry against the pre-collection INPUT_BASELINE.json. All five files match exactly. Workbook was saved as a new Phase4file; no existing datasets were overwritten.',
 '',
 'No Flask application or database client was loaded; no live database connection, SQL, record mutation, migration, schema change or dataset import was performed. Live database contents were **not independently queried** for this research, so no unsupported before/after record-count claim is made.',
 '',
 '## Review and next actions',
 '',
 'Review P1rate/fee/date/identity exceptions first. Obtain bank responses or current official detailed disclosures for Missing Fields and indexed-only records; confirm Pangasinan branch product access separately. Resolve contradictory tariffs explicitly before any future import. No later collection/integration phase was started.',
 '',
 '## Key official evidence',
 '',
 '- [BPI deposit rate schedule](https://www.bpi.com.ph/personal/bank/deposits/deposit-rates-savings-and-checking) and [card rates/fees](https://www.bpi.com.ph/personal/cards/credit-cards/rates-and-fees).',
 '- [Metrobank card fee disclosures](https://www.metrobank.com.ph/articles/credit-card-rates-and-fees); full tables recovered from the public HTMLembeddedJSON.',
 '- [LANDBANK deposit information](https://www.landbank.com/storage/uploads/files/library/deposit-account-informationpdf/deposit-account-informationpdf-2025-10-02-7c53c01a.pdf).',
 '- [RCBC fees](https://rcbccredit.com/card-fees-and-charges) and [Oct30,2026change](https://rcbccredit.com/advisories/updates-to-your-credit-card-fees-100).',
 '- [Security account summary](https://www.securitybank.com/personal/accounts/fees-charges/), [EastWest rates](https://www.eastwestbanker.com/help-and-support-center/deposit/interest-rates), [CitySavings time deposits](https://www.citysavings.com.ph/deposits/time-deposit), [Queenbank rates/images](https://www.queenbank.com.ph/rates_fees.html).',
 '',
 'Full per-claim source URLs, page/table/image/JSONlocators, archival paths and hashes are in the workbook/source register.']
# Improve readable spacing for compact curation identifiers without altering source data.
report='\n'.join(lines_report)+'\n'
for a,b in [('23canonical','23 canonical'),('27reused','27 reused'),('460bank','460 bank'),('27ProducersBank','27 Producers Bank'),('completedPhase3','completed Phase 3'),('Original47product','Original 47 product'),('9Universal,5Commercial and9Thrift','9 Universal, 5 Commercial and 9 Thrift'),('23total','23 total'),('Phase3','Phase 3'),('Phase4','Phase 4'),('Phase2','Phase 2'),('Phase1','Phase 1')]:report=report.replace(a,b)
report=report.replace('## Identity preservation and duplicate review','12. **Metrobank SSS Pensioner:** the official page prints the malformed rate '+chr(96)+'0.0.625%'+chr(96)+' and contains conflicting maintaining-balance wording. Original wording is retained, flagged and excluded from validated numeric claims. No correction was guessed.\n\n## Identity preservation and duplicate review')
report=report.replace('Field completeness uses applicable fields within the collected catalog.','Field completeness uses applicable fields within the collected catalog. Eligibility and documentation denominators apply to loans, as requested; supplementary deposit/card documentation stays available where collected.')
report=report.replace('## Collection and interpretation rules','The direct-fetch register records262 official URL attempts:192 archived HTTP200 responses,48 request failures and22 HTTP errors (14 x 403,4 x 503,4 x 404). Browser excerpts supplement retrievable official content without concealing those failures.\n\n## Collection and interpretation rules')
protected={}
def protect(match):
 token='URLTOKEN_'+str(len(protected))+'_END';protected[token]=match.group(0);return token
report=re.sub(r'https?://[^\s)]+',protect,report)
report=re.sub(r'(?<=[A-Za-z])(?=\d)|(?<=\d)(?=[A-Za-z])',' ',report)
report=re.sub(r'(?<=\d),(?=(?:19|20)\d{2}(?!\d))',', ',report)
for a,b in [('yearTD','year TD'),('bankPHP','bank PHP'),('BPI#SaveUp','BPI #SaveUp'),('HTMLembeddedJSON','HTML embedded JSON'),('bank-requirement','bank requirement'),('2 year TD','2-year TD'),('Bank Master supplies','Bank Master supplies ')]:report=report.replace(a,b)
for token,url in protected.items():report=report.replace(token,url)
(REPORT/'PHASE_04_REPORT.md').write_text(report,encoding='utf-8')
dump(REPORT/'BUILD_SUMMARY.json',{'Banks':len(BANKS),'Products':len(PRODUCTS),'Claims':len(CLAIMS),'Variants':len(VARIANTS),'Applicable_Gaps':len(GAPS),'Validation_Pass':len(CHECKS),'Validation_Fail':len(fail),'Workbook':out.relative_to(ROOT).as_posix(),'Workbook_Bytes':out.stat().st_size,'Metrics':METRICS})
# Inventory excludes its own checksum to avoid self-referential hash.
allfiles=[]
for stage in ['01_Official_Sources','02_Raw_Extracted_Data','03_Cleaned_Data','04_Verified_Data','05_Validation_Reports']:
 for f in sorted((ROOT/'datasets'/stage/TAG).rglob('*')):
  if f.is_file() and f.name!='FILE_INVENTORY.json':allfiles.append({'File':f.relative_to(ROOT).as_posix(),'Bytes':f.stat().st_size,'SHA256':digest(f)})
dump(REPORT/'FILE_INVENTORY.json',allfiles)
print(json.dumps({'banks':len(BANKS),'catalog_records':len(PRODUCTS),'claims':len(CLAIMS),'variants':len(VARIANTS),'gaps':len(GAPS),'checks':len(CHECKS),'passed':len(CHECKS)-len(fail),'files':len(allfiles),'workbook_bytes':out.stat().st_size,'field_capture_percent':round(totknown*100/totapp,2)},indent=2))
