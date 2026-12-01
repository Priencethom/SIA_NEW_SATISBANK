"""Finish Phase 8 reports and independent audit-trail checks from completed artifacts."""
import collections,csv,datetime as dt,hashlib,json,math,re
from pathlib import Path
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[3];DATA=ROOT/'datasets';OUT=DATA/'07_Final_Dataset';CHECKS=DATA/'05_Validation_Reports/Phase_08_Final_Integration'
csv.field_size_limit(32*1024*1024)
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rel(p):return Path(p).relative_to(ROOT).as_posix()
def cv(v):
 if v is None:return ''
 if isinstance(v,(dt.datetime,dt.date)):return v.isoformat()
 if isinstance(v,(dict,list)):return json.dumps(v,ensure_ascii=False,separators=(',',':'))
 return str(v)
def norm(v):
 s=cv(v)
 return re.sub(r'[T ]00:00:00$','',s)
def csvread(p):
 with Path(p).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def csvwrite(p,rows,h=None):
 h=h or list(rows[0])
 with p.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=h,lineterminator='\n');w.writeheader();w.writerows({k:cv(r.get(k)) for k in h} for r in rows)
def table(headers,rows):
 def cell(v):return cv(v).replace('|','\\|').replace('\n',' ')
 return '| '+' | '.join(headers)+' |\n| '+' | '.join('---' for _ in headers)+' |\n'+'\n'.join('| '+' | '.join(cell(v) for v in r)+' |' for r in rows)+'\n'
def pct(v):return f'{100*v:.2f}%'
build=read(CHECKS/'BUILD_RESULT.json');metrics=read(CHECKS/'METRICS.json');validation=read(CHECKS/'VALIDATION_RESULTS.json');stage=read(CHECKS/'STAGING_RESULT.json')
claims=read(DATA/'03_Cleaned_Data/Phase_07_Validation/Claims_Reviewed.json');changes=read(CHECKS/'TRANSFORMATIONS.json')
holds=read(CHECKS/'SEMANTIC_HOLDS.json');native=read(CHECKS/'NATIVE_EXCEL_VALIDATION.json')
contents={}
for name in build['Sheets']:
 contents[name]=csvread(OUT/'review_csv'/(re.sub(r'[^A-Za-z0-9]+','_',name).strip('_')+'.csv'))
approved=csvread(OUT/'approved_data/Published_Claims.csv');hist=csvread(OUT/'approved_data/Supported_Historical_Claims.csv');products=csvread(OUT/'approved_data/Supported_Product_Identities.csv')
extra=[]
def test(name,condition,detail=None):extra.append({'Check':name,'Result':'PASS' if condition else 'FAIL','Detail':detail})
# Reconstruct the entire transformation sequence for every changed original cell.
before=load_workbook(DATA/'E_Services & products.xlsx',read_only=True,data_only=False)
audits=collections.defaultdict(list)
for c in changes:audits[(c['Worksheet Name'],c['Record Identifier'],c['Field Changed'])].append(c)
audit_errors=[];corrected=collections.defaultdict(set);business_fields=collections.defaultdict(int)
for ws in before:
 rows=list(ws.values);headers=list(rows[0]);key=headers[0]
 if ws.title not in contents:continue
 for row_index,row in enumerate(rows[1:]):
  rid=cv(row[0]);final=contents[ws.title][row_index] if row_index<len(contents[ws.title]) else None
  if final is None:audit_errors.append((ws.title,rid,'missing'));continue
  for name,v in zip(headers,row):
   actual=final.get(name)
   if norm(v)==norm(actual):continue
   try:
    if math.isclose(float(v),float(actual),rel_tol=1e-14,abs_tol=1e-14):continue
   except (ValueError,TypeError):pass
   path=audits.get((ws.title,rid,name),[])
   if not path or norm(path[0]['Original Data'])!=norm(v) or norm(path[-1]['Updated Data'])!=norm(actual):
    audit_errors.append((ws.title,rid,name))
   else:corrected[ws.title].add(rid);business_fields[ws.title]+=1
test('Every original-cell correction has an old/new audit trail',not audit_errors,audit_errors[:10])
test('No application files present in generated artifacts',not [p.name for p in OUT.rglob('*') if p.name in {'app.py','auth.py','modules.py','onboarding.py'}])
test('Workbook unchanged by attempted native Excel check',native['BeforeSHA256']==native['AfterSHA256']==sha(OUT/'E_Services & products.xlsx'))
test('Native Microsoft Excel opened workbook read-only without error',native['Opened'] and native['ReadOnly'] and not native['Error'] and not native['Saved'])
test('Native Microsoft Excel confirmed all worksheet row counts',native['WorksheetCount']==len(build['Sheets']) and native['WorksheetRows']==build['Sheets'])
test('Final file hash matches completed build',build['Final_Workbook_SHA256']==sha(OUT/'E_Services & products.xlsx'))
apids={c['Record_ID'] for c in approved};hids={c['Record_ID'] for c in hist};held={r['Claim_ID'] for r in holds}
test('1190 prior supported claims reconcile to 1183 approved plus 7 held',len(apids)==1183 and len(held)==7 and len(apids|held)==1190 and not apids&held)
test('Held fee IDs have no approved fee worksheet rows',not held&{r['Claim ID'] for r in contents['Fees and Balances'] if r['Integration Status']=='VERIFIED_PUBLISHED_CLAIM'})
test('All approved fields retain original source scopes and raw values',all(r['Record_ID'] in apids for r in approved) and all(json.loads(r['Raw Claim JSON'])['Raw_Value']==next(c['Raw_Value'] for c in claims if c['Record_ID']==r['Claim ID']) for r in contents['Integration Claims']))
test('Historical record counts reconcile across claims, rates and fees',len(hist)==12 and sum(r['Integration Status']=='HISTORICAL_NOT_CURRENT' for r in contents['Interest Rates'])==11 and sum(r['Integration Status']=='HISTORICAL_NOT_CURRENT' for r in contents['Fees and Balances'])==1)
source_records=[r for r in contents['Source Provenance'] if r.get('Claim ID')]
test('Traceable integrated source records count reconciles',len(source_records)==1183+12+517==1712)
staged_by_key={r['record_key']:json.loads(r['raw_payload']) for r in csvread(OUT/'database_ready/sb_stage_records.csv')}
test('All financial CSV amount columns preserve NULL for percentage fees',all(not r['fee_amount'] for r in csvread(OUT/'database_ready/sb_stage_fees.csv') if 'PERCENT' in str(staged_by_key[r['fee_id']].get('Unit') or '')))
allresults=validation['Results']+extra
final_validation={'Checks':len(allresults),'Passed':sum(r['Result']=='PASS' for r in allresults),'Failed':sum(r['Result']=='FAIL' for r in allresults),'Results':allresults,'Input_Files_Checked':validation['Input_Files_Checked'],'Input_Changes':validation['Input_Changes'],'Live_Database_Accessed':False,'Native_Excel':'PASS: hidden read-only opening and all worksheet row counts confirmed; file closed without saving','Native_Error':native['Error'],'Engine_Limitation':validation['Engine_Limitation']}
(CHECKS/'FINAL_VALIDATION_RESULTS.json').write_text(json.dumps(final_validation,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
csvwrite(CHECKS/'FINAL_VALIDATION_RESULTS.csv',allresults,['Check','Result','Detail'])
assert final_validation['Failed']==0,extra
# Detailed metrics and status counts, with each denominator explicit.
csvwrite(OUT/'BEFORE_AFTER_COMPLETENESS.csv',metrics)
statuses=[]
for name,rs in contents.items():
 if any('Integration Status' in r for r in rs):
  for status,n in collections.Counter(r.get('Integration Status') or 'PRIOR_REGISTER_REFERENCE' for r in rs).items():
   statuses.append({'Dataset':name,'Status':status,'Rows':n,'Meaning':'Status applies to the stated row scope; identity or publication support never verifies all product details'})
csvwrite(OUT/'DATASET_STATUS_COUNTS.csv',statuses)
banks=read(DATA/'03_Cleaned_Data/Phase_06_Standardization/Bank_Master.json')
bank_metrics=[]
for b in banks:
 bid=b['Bank_ID']
 record={'Bank ID':bid,'Canonical Bank Name':b['Canonical_Bank_Name'],'Canonical Classification':b['Classification']}
 for name,label in [('Product Catalog','Catalog Rows'),('Interest Rates','Rate Rows'),('Fees and Balances','Fee Balance Rows'),('Source Provenance','Provenance Rows')]:
  record[label]=sum(r.get('Bank ID')==bid for r in contents[name])
 record['Supported Product Identities']=sum(p['Bank_ID']==bid for p in products)
 record['Approved Published Claims']=sum(c['Bank_ID']==bid for c in approved)
 record['Classification Result']=next(r['Classification Result'] for r in contents['Bank Master'] if r['Bank ID']==bid)
 record['Remaining Work']='No supported product identity collected' if record['Supported Product Identities']==0 else 'Product details/current terms/local availability require further evidence'
 bank_metrics.append(record)
csvwrite(OUT/'BANK_COVERAGE_AND_GAPS.csv',bank_metrics)
comparison_rows=[[m['Requirement'],m['Dataset'],m['Before Rows'],m['After Rows'],m['Added Rows'],f"{m['Before Substantive Cells']}/{m['Before Denominator']} ({pct(m['Before Field Completeness'])})",f"{m['After Substantive Cells']}/{m['After Denominator']} ({pct(m['After Field Completeness'])})",f"{m['Source Supported Profile Cells']}/{m['After Denominator']} ({pct(m['Source Supported Cell Rate'])})"] for m in metrics]
comparison_table=table(['ID','Dataset','Before rows','Final rows','Added','Before populated fields','Final populated fields','Final source-supported fields'],comparison_rows)
aggregate=[]
for req in ['D012','D013','D014','D015','D016','D017','D018']:
 ms=[m for m in metrics if m['Requirement']==req];bd=sum(m['Before Denominator'] for m in ms);ad=sum(m['After Denominator'] for m in ms)
 aggregate.append([req,pct(sum(m['Before Substantive Cells'] for m in ms)/bd),pct(sum(m['After Substantive Cells'] for m in ms)/ad),pct(sum(m['Source Supported Profile Cells'] for m in ms)/ad)])
aggregate_table=table(['Requirement','Phase 1 field completeness','Final field completeness','Final source-supported cell rate'],aggregate)
mapping_table=table(['Cohort','Phase 1 links','Final structural links','Final identity-supported links','What this proves'],[
 ['Original 362 rates','27/362 (7.46%)','299/362 (82.60%)','295/362 (81.49%)','Identity relationships only, not rate validity'],
 ['Original 96 fees','32/96 (33.33%)','77/96 (80.21%)','66/96 (68.75%)','Identity relationships only, not fee validity'],
 ['All final 466 rates','Not comparable','403/466 (86.48%)','399/466 (85.62%)','Includes 104 new granular published/historical rows'],
 ['All final 559 fee/balance rows','Not comparable','431/559 (77.10%)','420/559 (75.13%)','Bank/rail/client-scope rows legitimately have no product ID']])
comparison_text=f"""# Phase 8 before-and-after completeness report
As of 2026-11-29. Baseline: the original workbook and Phase 1 fixed field profiles. No live database access.

## Method
Field completeness counts substantive cells using the Phase 1 classifier and the same field lists. Blank, unknown, unverified, undisclosed and unmapped placeholders do not count. Machine-status placeholders are also excluded. Populated values are not automatically verified. Final source-supported cells require an explicit claim/identity reference in Field Evidence JSON; identity evidence supports the name/URL/publication context, never every product term. Historic evidence is identified separately and is not a current-offer certification.

Open product, tier and fee universes have no defensible expected total. Missing total products are therefore UNKNOWN, not zero. New granular rows change the field denominator; declines such as Product Catalog 53.07% to 35.81% reflect the larger and more honestly sparse catalog, not deletion of evidence. D013 combines Loan Types and Loan Product Details in the Completion sheet. D018 is a validation register: 0% source-supported financial-fact cells does not mean automated tests failed.

## Dataset comparison
{comparison_table}
## D012–D018 requirement aggregates
{aggregate_table}
## Fixed original-cohort and final mapping comparison
{mapping_table}
Of the previously unmapped 335 rate records, 273 now have reliable identity mappings and 62 remain unresolved. Of 64 previously unmapped fee records, 47 now have mappings and 17 remain unresolved. One earlier ambiguous rate aggregate and two earlier ambiguous fee aggregates were withdrawn rather than forced. Financial values were not verified merely by matching a product ID.

## Bank coverage and verification
All 49 canonical banks remain in both bank-level matrices and Bank Master. Product Catalog has references for 40/49 banks, but only 32/49 (65.31%) have a supported product identity. Approved published claims cover 33/49 banks, including bank-level transfer-fee evidence without a named product. Published rate claims cover 20 banks; published fee claims cover 30. See BANK_COVERAGE_AND_GAPS.csv for every bank, including the 17 without a supported identity. Product Catalog row coverage must not be presented as bank-service completeness.

Phase 1 recorded zero independently verified financial rows. Final integration contains 93 supported published interest claims and 462 fee/balance claims (not wholly verified/current contracts), plus 11 historical rates and one historical fee. Source Provenance grew from 205 reference rows to 1,917: 1,183 approved claim proofs, 12 historical proofs, 517 identity-only proofs and 205 retained unresolved references. Thus 1,712/1,917 (89.31%) provenance rows have integrated claim/identity traceability; missing publication/effective dates and current validity remain separate gaps. This is distinct from the 74.53% source-supported profile-cell rate for D017.

## Corrections, resolutions and unresolved work
All {len(changes):,} transformations are recorded in Change Log and the full JSON audit. Counts of corrected original records below exclude newly appended records and added metadata columns; one record can have multiple changed cells.

{table(['Original worksheet','Original records corrected','Existing cells changed'],[[name,len(ids),business_fields[name]] for name,ids in sorted(corrected.items())])}
The seven semantic fee errors are quarantined in Validation, Integration Claims and SEMANTIC_HOLDS.json. Thirty exact duplicate claim occurrences are flagged and excluded from approved claims. No evidence or raw occurrence was erased. Four canonical/BSP classification conflicts remain unresolved, with canonical labels preserved. Phase 7's 13,832 overlapping prior finding reassessments and 2,202 supplemental unresolved gaps are exported in full; those are overlapping cohorts, not unique remaining defects.

CSV counterpart: BEFORE_AFTER_COMPLETENESS.csv. Full row-status counts: DATASET_STATUS_COUNTS.csv. Field-level audit: review_csv/Integration_Claims.csv and review_csv/Source_Provenance.csv.
"""
(OUT/'BEFORE_AFTER_COMPLETENESS_REPORT.md').write_text(comparison_text,encoding='utf-8')
validation_text=f"""# Phase 8 data validation report
As of 2026-11-29.

Automated result: **{final_validation['Passed']}/{final_validation['Checks']} passed; {final_validation['Failed']} failed**. Full actual results: ../05_Validation_Reports/Phase_08_Final_Integration/FINAL_VALIDATION_RESULTS.json and .csv.

## Workbook and integrity
OOXML ZIP CRC/readability and complete openpyxl read-back passed. All 25 sheets are readable; original 21 sheet names/order and original column prefixes are preserved. Header styling, wrapping, widths, filters, frozen headers, percentages and conditional formatting are present. Excel formulas do not execute from imported source text. All workbook CSV values match saved Excel cells, allowing only floating-point serialization tolerance of 1e-14. Bank/product/rate/fee/loan/source PK/FK checks, same-bank relationships, original-ID retention and before/after metric recomputation passed.

All {validation['Input_Files_Checked']:,} input-baseline files remain byte-identical, including original workbook and prior phase artifacts. Original and Phase 1/Phase 8 backups match SHA-256 {build['Original_SHA256']}. Raw, historical and LGU sheet cell contents remain intact. Every correction to an original cell has a recorded old/new transformation. No live database connection, schema migration, application initialization or user-record operation occurred.

## Native Microsoft Excel check
Microsoft Excel opened the final workbook successfully in a hidden, read-only instance. It confirmed all 25 worksheets and their exact row counts, including 545 products, 466 rates and 559 fee/balance rows. The file was closed without saving and its SHA-256 remained unchanged. Initial restricted-session COM initialization failed; the authorized read-only check succeeded outside that session. The script and actual native results are in validate_native_excel.ps1 and NATIVE_EXCEL_VALIDATION.json. This confirms native opening; a human visual review is separate.

## Evidence and classification
All 5,458 prior claim occurrences survive with raw JSON. Thirty duplicates are flagged; 1,183 approved published claims and 12 supported historical claims have archive hashes, locators, exact wording and claim provenance. The seven semantic fee holds do not appear in approved financial exports. The 517 supported product identities do not imply complete financial details. Four bank-classification conflicts remain explicit; no canonical bank ID or classification was silently replaced. Missing, undisclosed, not-applicable, historical, conflicting and unresolved states remain distinct.

## Database compatibility
The CSVs under database_ready match exact existing staging columns and enums from database/phase3/final_schema.sql. A logical SQLite translation of that DDL loaded all 1,943 staging records with clean foreign keys and checked string lengths/date formats. This validates schema compatibility logic; **no native MySQL server execution was performed**.

Negative tests rejected an invalid bank FK, cross-bank product FK, invalid availability enum, unjustified VERIFIED evidence, malformed JSON, product scope without a product ID, a negative fee, a rate/period mismatch, reversed dates and duplicate product IDs. These tests use an in-memory isolated database only.

Operational VERIFIED requires reviewer/verification/expiry metadata not supplied by source publication. Exports therefore use CORROBORATED, preserving original Phase 7 status in raw_payload. Existing service taxonomy IDs remain NULL pending approved mappings. Percentage fees retain raw rate/basis instead of being coerced to money. All package-local surrogate IDs require rebasing/natural-key reconciliation before any future live import. The batch is PENDING, not an executed import.

## Limits
Passing structural tests does not resolve the substantive evidence gaps, source conflicts, missing effective dates, sparse loan details or present offer/local availability questions. No current product guarantee or 100% completeness is claimed.
"""
(OUT/'DATA_VALIDATION_REPORT.md').write_text(validation_text,encoding='utf-8')
status_table=table(['Dataset','Status','Rows'],[[r['Dataset'],r['Status'],r['Rows']] for r in statuses if r['Dataset'] in {'Service Availability','Loan Types','Loan Product Details','Product Catalog','Interest Rates','Fees and Balances','Source Provenance','Validation'}])
sheet_table=table(['Worksheet','Final data rows'],[[n,v] for n,v in build['Sheets'].items()])
staging_table=table(['Staging table','Rows'],[[n,v] for n,v in stage['Tables'].items()])
claim_status=collections.Counter(r['Final Disposition'] for r in contents['Integration Claims'])
report=f"""# SatisBank Services and Products — Phase 8 final report
**Date:** 2026-11-29  
**Outcome:** Integration and automated validation complete; submitted for external review. Phase 9 has not started. No live database or application files were modified.

## Deliverables
- Final workbook: datasets/07_Final_Dataset/E_Services & products.xlsx
- Database-ready staging CSVs and dependency/hash manifests: database_ready/
- Approved published claims, supported identities and separately supported history: approved_data/
- Complete worksheet CSV exports, raw-row snapshots, source registry, ID registry and prior issue registers: review_csv/
- BEFORE_AFTER_COMPLETENESS_REPORT.md and BEFORE_AFTER_COMPLETENESS.csv
- DATA_VALIDATION_REPORT.md and DATASET_STATUS_COUNTS.csv
- BANK_COVERAGE_AND_GAPS.csv
- Actual test results, isolated SQL harness, transformation log, baseline and reproducible scripts: datasets/05_Validation_Reports/Phase_08_Final_Integration/
- File inventory with SHA-256: FILE_INVENTORY.csv

## Reconciliation of the interrupted implementation
The generated files confirm 545 product rows, 466 rate rows, 559 fee/balance rows and 517 supported product identities. The prior 1,190 supported-claim count describes the Phase 7 gate, **not the final financial approval set**. Phase 8 semantic review withheld seven incorrectly typed fee excerpts, leaving **1,183 approved published claims**. All 1,190 occurrences remain traceable. Twelve supported historical claims are separate: 11 rates and one fee. A further 12 historical claims remain audit-only because support was insufficient for integration. All 24 historical claim occurrences remain in the audit; the original five-row Historical Offers sheet is also preserved and must not be added to that count as independent deduplicated claims.

Thirty exact duplicate occurrences remain flagged, excluded from the approved set. There are 5,458 audit occurrences and 5,428 unique claims. No unverified record was promoted solely because fields were populated. Catalog identities increased from 47 legacy rows to 545 rows: 517 supported identities and 28 unresolved legacy references. The other 171 unresolved research catalog candidates remain in the prior reviewed registry/audit rather than becoming approved final catalog products.

## Dataset totals, new rows and completeness
{comparison_table}
Field completeness and source verification are separate. New granular rows alter denominators; a lower completeness percentage can reflect more honestly uncollected details rather than data loss. Neither row coverage nor source publication proves a current offer. The expected universe of all products, tiers and fees is unknown, so missing products and completion are not invented.

Requirement-level aggregate percentages:
{aggregate_table}
All final worksheet totals:
{sheet_table}
The original 21 worksheets remain in order. Necessary appended sheets are Bank Master, Integration Claims, Record Mapping and Completion Comparison. Existing names Fees and Balances and Validation implement the requested “Fees and Minimum Balances” and “Data Validation” concepts without breaking their original names. Original columns retain their prefix order; additional columns separate support, scope and lineage.

## Verified, unverified and historical row classifications
{status_table}
A “partially verified identity” row verifies the named identity/publication context, not the entire row. Legacy original financial wording is reference-only with an explicit disposition. Source Provenance rows distinguish claim-level proofs, historical proofs, identity-only proofs and unsupported old citations. No row is approved for guaranteed current use.

Final claim dispositions:
{table(['Final disposition','Occurrences'],[[k,v] for k,v in sorted(claim_status.items())])}
The 1,183 approved claims represent many attributes, including names, requirements, terms and descriptions; they are not 1,183 financial products. Their source-backed rate subset has 93 rows and their fee/balance subset has 462 rows. Complete raw wording, currency, rate periods, financial basis, tiers, effective/expiration dates when explicit and eligibility conditions remain available in the approved CSV/raw payloads.

## Bank coverage, mappings and source verification
All 49 canonical bank IDs are retained. Supported product identities exist for 32 banks; approved claim evidence covers 33, including bank-level rail fees without invented product IDs. Catalog references cover 40 banks. Rates and fees can legitimately have no product mapping when the source is bank/rail/client-level or unresolved. BANK_COVERAGE_AND_GAPS.csv lists all 49 banks.

{mapping_table}
Source Provenance contains 1,917 rows, of which 1,712 carry integrated claim/identity support (89.31% traceable-row coverage): 1,183 approved claims, 12 historical claims and 517 identity proofs. The other 205 original citations remain unresolved references. There are 185 distinct source keys for approved claims; reused official documents can support multiple scoped records. The complete earlier registry has 910 source references, including failed/unverified sources; they are not all treated as verified. Dates and current validity remain separately assessed.

## Corrections and audit trail
There are {len(changes):,} field transformations, including metadata additions; this is not a count of unique corrected banking facts. Detailed corrected-original-record counts and old/new values are in BEFORE_AFTER_COMPLETENESS_REPORT.md, Change Log and TRANSFORMATIONS.json. Original source workbook, historical/raw sheets and earlier phase files are preserved.

Canonical bank/product identities and approved mappings were standardized without changing bank IDs. Ambiguous aggregates (including combined product variants) were not forced into a single product. Monthly add-on, annual interest, APR/EIR, promotional increments, marginal tiers and whole-balance schedules remain distinguished. A missing amount is never zero. Regulatory authorization is never substituted for product availability, and national publication never establishes a Pangasinan branch offer.

Seven fee-attribute errors remain held:
{table(['Claim ID','Reason'],[[r['Claim_ID'],r['Reason']] for r in holds])}
Four classification conflicts remain explicit: SB-002 Asia United Bank, SB-004 Bank of Commerce, SB-016 EastWest and SB-027 Philtrust; canonical Commercial Bank versus BSP Universal Bank. Canonical labels were retained. BSP public evidence is dated, and the later unavailable endpoint was not treated as confirmation of every institution's present operation.

The Phase 7 reassessment registers are preserved: 13,832 overlapping core findings, including structural mapping resolutions and retained conflicts, plus 2,202 supplemental gaps still lacking exact product-field proof. These are overlapping review cohorts, not a unique total of defects. Phase 8 does not auto-close old issues based on unrelated bank-level evidence.

## Validation and integrity
**{final_validation['Passed']}/{final_validation['Checks']} automated checks passed; {final_validation['Failed']} failed.** Tests cover read-back, ZIP CRC, stable IDs, same-bank FKs, source archives and hashes, exact raw JSON, duplicate/hold segregation, missing/status handling, numeric/date/null semantics, CSV/Excel agreement, completeness recomputation and complete original-cell audit trails.

All {validation['Input_Files_Checked']:,} baseline inputs remain byte-identical. Original workbook and both preserved original backups retain SHA-256:
{build['Original_SHA256']}

Final workbook SHA-256:
{sha(OUT/'E_Services & products.xlsx')}

No live database connection/import, schema migration, backend/frontend update or user-record operation occurred. Database/phase3/final_schema.sql remains unchanged. The output workbook is a separate file; the original was not overwritten.

Native Microsoft Excel successfully opened the workbook read-only, confirmed all 25 worksheet row counts, and closed without saving. Its before/after hashes match. OOXML/openpyxl checks also passed. A human visual inspection remains a review item; no screenshot-based visual approval is claimed.

## Database compatibility and reproducibility
{staging_table}
The staging package contains 1,943 stage records: 49 bank references, 517 product identities, 1,183 approved claims and 194 bank/category service references. The 93 rates and 462 fee/balance rows are subsets of the approved claims; remaining claims are OTHER payloads, preserving named loan terms and requirements because the existing staging schema has no loan-detail table.

Headers, enum values, string lengths, date formats, check constraints and FKs were checked against the existing schema, translated to an isolated SQLite harness. No native MySQL execution occurred. Ten negative tests demonstrated invalid-data rejection. Full raw fields are retained where the fixed schema cannot express scoped details.

Use real CSV parsing, UTF-8 without BOM, and empty cells as SQL NULL. Do not bulk-load review_csv/ into operational tables. Follow database_ready/CSV_MANIFEST.json and README.md for dependency order. IDs are package-local: any later approved live load requires surrogate-ID rebasing and natural-key matching. Service taxonomy IDs remain NULL pending an approved mapping. Evidence is CORROBORATED in the schema rather than operational VERIFIED; reviewer/expiry metadata was not invented. Batch status remains PENDING.

Reproducible scripts (run from New_Satisbank, only when regenerating is necessary):
1. python -B datasets/05_Validation_Reports/Phase_08_Final_Integration/build_phase08.py
2. python -B datasets/05_Validation_Reports/Phase_08_Final_Integration/build_staging.py
3. python -B datasets/05_Validation_Reports/Phase_08_Final_Integration/validate_phase08.py
4. python -B datasets/05_Validation_Reports/Phase_08_Final_Integration/finalize_phase08.py

## Remaining limitations and Phase 9 readiness
The final dataset is ready for **Phase 8 review and an approved Phase 9 staging rehearsal**, not an automatic live import. Phase 9 has not started.

Before operational deployment: approve dataset source/version, resolve or explicitly quarantine the four classification conflicts, retain the seven fee holds, map the controlled service taxonomy, reconcile surrogate IDs with existing records, run a native MySQL rehearsal and complete native Excel visual review. Missing product details, unverified legacy terms, dates, current rates/promotions, rural-bank disclosures and local branch availability require further authoritative evidence. Twenty-eight unresolved catalog references and 17 banks without a supported product identity remain explicit limitations. No claim of 100% completion or guaranteed current offers is made.

Awaiting user review and approval; no further phase is authorized by this report.
"""
(OUT/'SERVICES_AND_PRODUCTS_FINAL_REPORT.md').write_text(report,encoding='utf-8')
(OUT/'README.md').write_text("""# Phase 8 final dataset
Start with SERVICES_AND_PRODUCTS_FINAL_REPORT.md. The updated workbook is E_Services & products.xlsx.
approved_data contains gated published claims and separate supported history. review_csv contains reference, unresolved and audit records as well as supported records; it is not an operational import set.
database_ready contains schema-aligned STAGING ONLY CSVs. No live import occurred. See its README and manifests.
The original workbook and all previous phase artifacts remain unchanged. File hashes appear in FILE_INVENTORY.csv.
""",encoding='utf-8')
# Inventory deliberately excludes itself to avoid a circular checksum.
inventory=[]
for p in sorted(OUT.rglob('*')):
 if p.is_file() and p.name!='FILE_INVENTORY.csv':
  inventory.append({'Relative Path':p.relative_to(OUT).as_posix(),'Bytes':p.stat().st_size,'SHA256':sha(p),'Role':'STAGING ONLY' if 'database_ready' in p.parts else 'APPROVED PUBLICATION / SEPARATE HISTORY' if 'approved_data' in p.parts else 'REVIEW / AUDIT'})
csvwrite(OUT/'FILE_INVENTORY.csv',inventory)
summary={'Phase':8,'Status':'COMPLETE_FOR_REVIEW','Workbook':rel(OUT/'E_Services & products.xlsx'),'Workbook_SHA256':sha(OUT/'E_Services & products.xlsx'),'Tests_Passed':final_validation['Passed'],'Tests_Failed':final_validation['Failed'],'Native_Excel':'PASS_READ_ONLY','Approved_Claims':len(approved),'Phase7_Verified_Claims':1190,'Semantic_Holds':len(holds),'Supported_Identities':len(products),'Supported_Historical_Claims':len(hist),'Input_Files_Unchanged':validation['Input_Files_Checked'],'Output_Files':len(inventory)+1,'Phase9_Started':False,'Live_Database_Accessed':False,'Native_MySQL_Executed':False}
(CHECKS/'FINAL_SUMMARY.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False))
