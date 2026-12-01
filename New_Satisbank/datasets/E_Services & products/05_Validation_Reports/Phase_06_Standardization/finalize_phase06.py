"""Write the Phase 6 review report and file inventory after successful validation."""
import csv,hashlib,json,re,zipfile
from collections import Counter
from pathlib import Path
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[3];TAG='Phase_06_Standardization';OUT=Path(__file__).parent
C=ROOT/'datasets/03_Cleaned_Data'/TAG
def rd(p):return json.loads(p.read_text(encoding='utf-8'))
m=rd(OUT/'NORMALIZATION_METRICS.json');counts=rd(OUT/'RECORD_COUNTS.json')
tests=rd(OUT/'VALIDATION_RESULTS.json');assert tests and all(t['Result']=='PASS' for t in tests)
integ=rd(OUT/'INPUT_INTEGRITY_RESULTS.json');assert all(t['Result']=='UNCHANGED' for t in integ)
maps={r['Dataset']:r for r in m['Mapping']}
rates=maps['Original Interest Rates'];fees=maps['Original Fees and Balances']
resolution=rd(C/'Resolution_Audit.json');action=Counter(r['Action'] for r in resolution)
products=rd(C/'Products.json');claims=rd(C/'Claims_All.json')
loans={p['Product_ID'] for p in products if p['Service_Category'].startswith('LOAN_')}
loanlinked={r['Product_ID'] for r in claims if r['Product_ID'] in loans}
new=[p for p in products if p['Source_Phase']=='P6']
csvs=list(C.glob('*.csv'));dups=rd(C/'Product_Duplicate_Review.json')
raw=rd(C/'Raw_Records.json');baseline=rd(OUT/'INPUT_BASELINE.json')
rawmap={r['Raw_Ref']:r for r in raw}
catalog_audit=[{'Product_ID':p['Product_ID'],'Raw_Ref':p['Raw_Ref'],'Original_Values_JSON':rawmap[p['Raw_Ref']]['Raw_Values_JSON'],
 'Final_Values_JSON':json.dumps(p,ensure_ascii=False,sort_keys=True),'Rule':'Final catalog scope, parent-product and currency-family metadata; original ID/source retained'} for p in products]
with (OUT/'CATALOG_FINALIZATION_AUDIT.csv').open('w',encoding='utf-8',newline='') as f:
 wr=csv.DictWriter(f,fieldnames=list(catalog_audit[0]),lineterminator='\n');wr.writeheader();wr.writerows(catalog_audit)
(OUT/'CATALOG_FINALIZATION_AUDIT.json').write_text(json.dumps(catalog_audit,ensure_ascii=False,indent=2),encoding='utf-8')
with (OUT/'INPUT_INTEGRITY_RESULTS.csv').open('w',encoding='utf-8',newline='') as f:
 wr=csv.DictWriter(f,fieldnames=list(integ[0]),lineterminator='\n');wr.writeheader();wr.writerows(integ)
xf=OUT/'PHASE_06_CLEANED_DATA.xlsx';book=load_workbook(xf)
for title,records in [('Catalog_Final_Audit',catalog_audit),('Input_Integrity',integ)]:
 if title in book.sheetnames:del book[title]
 ws=book.create_sheet(title);ws.append(list(records[0]))
 for r in records:
  ws.append(list(r.values()))
 for row in ws:
  for cell in row:
   if isinstance(cell.value,str):cell.data_type='s'
 ws.freeze_panes='A2';ws.auto_filter.ref=ws.dimensions
book.save(xf);book.close()
book=load_workbook(xf,read_only=True,data_only=False)
assert book['Catalog_Final_Audit'].max_row==len(products)+1 and book['Input_Integrity'].max_row==len(integ)+1
expected=[list(r.values()) for r in catalog_audit];actual=[list(r) for r in list(book['Catalog_Final_Audit'].values)[1:]]
assert actual==expected
book.close()
report=f"""# Phase 06 — Cleaned Services and Products Dataset

Review date: **29 November 2026, Asia/Taipei**.

Phase 6 consolidation, normalization and artifact validation are complete. The deliverable is a separate research dataset. Original workbooks, prior evidence and the live database were not overwritten or imported.

## Deliverables

- [PHASE_06_CLEANED_DATA.xlsx](PHASE_06_CLEANED_DATA.xlsx)
- [UTF-8 CSV and JSON datasets](../../03_Cleaned_Data/Phase_06_Standardization/)
- [Validation results](VALIDATION_RESULTS.json)
- [Input integrity results](INPUT_INTEGRITY_RESULTS.json)
- [File inventory](FILE_INVENTORY.csv)

The package covers **49 canonical banks**, **{m['Products']} retained or added product identities/references**, **{m['All_Claims']} claim records**, **{len(raw)} preserved input-row snapshots**, and **{len(csvs)} UTF-8 CSV tables**. Product references include original unnamed/aggregate records retained for audit; these totals do not mean every product or financial value is verified.

## Original unmapped records

| Original cohort | Previously unmapped | New supported links | Still unresolved within cohort | New mapping rate |
|---|---:|---:|---:|---:|
| Interest Rates | {rates['Previously_Unmapped']} | {rates['New_Supported_Product_Links']} | {rates['Still_Unmapped_From_Original_Cohort']} | {rates['New_Supported_Product_Links']/rates['Previously_Unmapped']:.2%} |
| Fees and Balances | {fees['Previously_Unmapped']} | {fees['New_Supported_Product_Links']} | {fees['Still_Unmapped_From_Original_Cohort']} | {fees['New_Supported_Product_Links']/fees['Previously_Unmapped']:.2%} |

The original 362 rate rows had 335 unmapped and 27 linked rows. One ambiguous aggregate link was withdrawn, while 26 existing links were retained or corrected. The resulting rate mapping table has **299 linked and 63 unresolved rows**, including the withdrawn aggregate.

The original 96 fee/balance rows had 64 unmapped and 32 linked rows. Two ambiguous aggregate links were withdrawn; 30 existing links were retained or corrected. The resulting table has **77 linked and 19 unresolved rows**, including those withdrawals.

**A product link does not verify a financial amount.** The original unmapped fee cohort contains undisclosed fee schedules. Their supported identity links do not turn missing fees into known amounts or zero.

The 69 original loan-detail rows are bank-level **Category Disclosure** records, rather than named product contracts. They remain category-scoped with null product IDs. Named loan information collected in Phases 3–5 remains linked to its supported IDs: **{len(loanlinked)} loan-product identities** have associated claim records. Generic categories were not assigned to a convenient named loan.

Eleven of the 20 canonical-bank BDA listings received supported product links. Generic BSP transfer and card-issuer fees retain bank/rail/client/channel or issuer scope, rather than being copied into every account or card product.

## Standardization rules

| Area | Treatment |
|---|---|
| Bank identity | Existing bank IDs, canonical names, legal names and classifications from the unchanged 49-bank master |
| Product identity | Existing IDs/reservations preserved; exact names and documented same-bank aliases; no fuzzy automatic assignment |
| Categories | Shared service-category codes with the original category retained |
| Financial values | Explicit scalar or simple range parsed without changing the original amount; composite schedules remain intact |
| Currencies | Explicit ISO denomination or official currency name; amount-level currency overrides a conflicting generic column label; no exchange-rate conversion |
| Rate periods | Annual, monthly, daily, undisclosed and multiple-period statements distinguished; APR, EIR and add-on bases retained |
| Fees | Standard fee-type codes and disclosed charging frequency; customer and channel scopes preserved |
| Dates | ISO normalization with day/month/year/quarter precision; unknown dates remain blank |
| Verification | VERIFIED, HISTORICAL, UNVERIFIED, NOT_APPLICABLE, NOT_PUBLICLY_DISCLOSED and CONFLICTING kept separate |
| Duplicates | Exact scoped/evidence duplicates excluded from analytical views, retained in all-records and raw audit |
| Provenance | Source key, archive/hash, locator, original row and transformation history retained |

VERIFIED means supported officially published content. It does **not** guarantee current booking availability. Unknown dates, customer eligibility and terms still require review. An old publication year alone does not establish expiration, and an access or upload date never becomes a product effective date.

No monthly rates were multiplied by 12, no gross/net conversion was invented, and promotional totals were not added together or substituted for regular rates. N/A, unknown and zero remain distinct.

## Reconciled financial contexts

### BPI: different currency variants

The archived official deposit-rate tables contain a PHP Maxi-Saver passbook row at **0.125%** and a USD passbook row at **0.100%**. Their balance columns explicitly identify the currencies. Currency context was restored instead of treating these as competing rates for the same denomination.

The relevant official source is [BPI savings and checking deposit rates](https://www.bpi.com.ph/personal/bank/deposits/deposit-rates-savings-and-checking), archived tables 5 and 8. The shared product-family ID is retained; currency variants remain distinct.

### Metrobank: different named checking products

The official page separately labels **AccountOne** at PHP25,000 initial/maintaining balance and **Regular Checking** at PHP10,000. Two supported child-product identities were added under the existing checking-family reference, and the affected claims now link to the correct child IDs. Amounts were not overwritten to select one supposed universal minimum.

Evidence: [Metrobank checking accounts](https://www.metrobank.com.ph/personal/accounts/checking), archived content C49–60.

### LANDBANK: denomination and tenor

Two original rows used a generic PHP currency column while their actual values explicitly said **USD2,000** and **USD10,000**. The literal amount denominations were preserved as USD; no monetary conversion occurred.

The official collected HYUSDTD schedule distinguishes **USD2,000–9,999.99 for two years** from **USD10,000 for three years**. Two structured tenor-specific records were derived from that verified wording. The original rows remain unverified because their own tenors were omitted; related variants are review references, not forced assignments.

The original raw values, old currency metadata and applicable source/claim IDs are recorded in Resolution_Audit and Transformation_Audit.

### Tonik: dated new-booking schedule

The 14 February 2026 six-month 6% FAQ remains historical. The explicitly dated **24 August 2026** schedule supplies the newer booking terms: six-month base 4%, with the separately conditional one-percentage-point increment. Existing contracted deposits retain booking terms.

The original main-account 1% record was unverified; the official collected account table supports 0.1%. Supported evidence is preferred in the verified research view without inventing the date of that account-rate change.

Evidence: [Tonik deposit interest rates](https://tonikbank.com/deposit-interest-rates/).

### Promotions and unresolved disclosures

Maya Personal Goals retains its dated October–December 2026 **marginal** promotional tiers. UNO's October 2026 bonus remains expired. Neither becomes ordinary current savings interest.

Security Bank product identities are supported, but the original workbook and differing official page/search captures contain inconsistent indicative TD rates without a resolving effective date. Those snapshots are retained as conflicting, not selected as one current quote. Evidence: [Security Bank time-deposit rates](https://www.securitybank.com/personal/accounts/time-deposit/time-deposit-rates/).

Other unresolved items include Maya TD boosted figures and fee discrepancies, UNO TD ceilings/InstaPay fees, GoTyme crediting cadence, and conditional regulator/bank fee disclosures. The **{len(rd(C/'Conflict_Register.json'))} consolidated conflict groups** complement the retained prior-phase issue register; their counts measure different scopes.

## Product identities added in this phase

| Product ID | Bank | Official identity / supported family |
|---|---|---|
"""
for p in new:report+=f"| {p['Product_ID']} | {p['Bank_ID']} | {p['Official_Product_Name']} |\n"
report+=f"""
These {len(new)} additions have archived official identity evidence. They do not assert that every legacy financial row attached to that identity is verified or currently applicable.

## Duplicate handling and audit trail

**{m['Exact_Duplicate_Claims']} exact duplicate claims** are flagged and excluded from analytical/status views. They remain in Claims_All and Raw_Records. Duplicate matching includes product, financial field, value, evidence, dates, customer, currency, channel, tenor and temporal scope. Different loan categories or customer/rail scopes are not collapsed merely because their values match.

**{len(dups)} possible product-alias groups** remain review-only. Distinct assigned product IDs were not silently merged.

Every transformation has a raw-row reference and original/standardized values in Transformation_Audit. Final audit events include product corrections, recovered currency context, verification state, duplicate disposition and conflict handling. The complete original workbook is also retained as a byte-identical backup.

The [catalog finalization audit](CATALOG_FINALIZATION_AUDIT.csv) additionally records every final catalog row against its original input, including parent/child and multi-currency family metadata. It is included as Catalog_Final_Audit in the workbook; full input-integrity results are also available in its Input_Integrity sheet.

There are **{len(resolution)} resolution/scope audit events**. These include currency recovery, named-product disambiguation and explicit dated supersession. They are not a count of independently eliminated financial conflicts.

## Status-separated records

The following counts exclude exact duplicates and partition the unique claims:

| Status | Records |
|---|---:|
"""
for st,num in m['Status_Counts_Unique'].items():report+=f"| {st} | {num} |\n"
report+="""
Source_Verified includes supported product wording and nonfinancial requirements as well as financial disclosures. It is not a list of guaranteed current numerical offers. Rates, Fees, Balances and Loan_Details retain their status columns for filtering.

The original workbook’s earlier/updated raw snapshots remain preserved as raw evidence and are not re-imported as additional cleaned financial facts. Out-of-master/unmatched BSP institutions remain separate; no bank IDs were invented.

## File organization

| Folder under datasets/ | Contents |
|---|---|
| 01_Official_Sources/Phase_06_Standardization/ | Focused official source captures and attempt manifest |
| 02_Raw_Extracted_Data/Phase_06_Standardization/ | Targeted browser evidence and extracted public source text/tables |
| 03_Cleaned_Data/Phase_06_Standardization/ | Complete UTF-8 CSV/JSON tables and copied, extended product-ID registry |
| 04_Verified_Data/Phase_06_Standardization/ | Source-verified disclosure and resolution views |
| 05_Validation_Reports/Phase_06_Standardization/ | Clean workbook, report, scripts, metrics, validation and integrity results |
| 06_Backup/Phase_06_Standardization/ | Original services workbook backup |

CSV files use UTF-8 without BOM, comma separators and quoted strings. Empty numeric fields are unknown, not zero. Composite schedules and raw JSON should be imported as text. Excel cells are literal strings with no executable formulas.

## Validation and preservation

"""
report+=f"""**{len(tests)}/{len(tests)} checks passed.** Actual results are in [JSON](VALIDATION_RESULTS.json), [CSV](VALIDATION_RESULTS.csv) and the workbook.

Validation covers the original unmapped cohorts, same-bank product references, preserved IDs and raw values, scope-aware duplicates, financial periods/currencies, restored BPI/Metrobank/LANDBANK contexts, historical promotions, every CSV/Excel cell, UTF-8 encoding, source hashes and workbook ZIP integrity.

All **{len(integ)} pre-existing input files** match their recorded baseline hashes, including the original workbook and Phase 2–5 evidence/output files. The [original backup](../../06_Backup/Phase_06_Standardization/E_Services%20%26%20products_ORIGINAL.xlsx) matches the original workbook byte for byte.

No application files, live records, database schema or original datasets were changed. The live database was not queried; no new live-database snapshot is claimed.

## Remaining limitations and next step

The unresolved mappings and conflicts are documented for official-source follow-up. Generic scopes and incomplete eligibility/tenor information remain explicit. No arbitrary financial value, bank identity, product mapping or effective date was inserted to make the dataset appear complete.

The package is ready for review as the Phase 6 cleaned research deliverable. Review the unresolved tables before any import. No following phase or live import was started.

## Reproduction

From the project root, run the following in order against the retained inputs:

1. python -B datasets/05_Validation_Reports/Phase_06_Standardization/build_phase06.py
2. python -B datasets/05_Validation_Reports/Phase_06_Standardization/validate_phase06.py
3. python -B datasets/05_Validation_Reports/Phase_06_Standardization/finalize_phase06.py

Collection is separate and is not repeated by these commands. Existing inputs remain read-only.
"""
(OUT/'PHASE_06_REPORT.md').write_text(report,encoding='utf-8')
# Final package readability check and complete generated-file inventory.
xf=OUT/'PHASE_06_CLEANED_DATA.xlsx'
with zipfile.ZipFile(xf) as z:assert z.testzip() is None
inv=[]
for stage in ['01_Official_Sources','02_Raw_Extracted_Data','03_Cleaned_Data','04_Verified_Data','05_Validation_Reports','06_Backup']:
 folder=ROOT/'datasets'/stage/TAG
 for p in sorted(folder.rglob('*')):
  if not p.is_file() or p.name in ['FILE_INVENTORY.csv','FILE_INVENTORY.json']:continue
  inv.append({'Relative_Path':p.relative_to(ROOT).as_posix(),'Bytes':p.stat().st_size,'SHA256':hashlib.sha256(p.read_bytes()).hexdigest()})
dump=lambda p,v:p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
dump(OUT/'FILE_INVENTORY.json',inv)
with (OUT/'FILE_INVENTORY.csv').open('w',encoding='utf-8',newline='') as f:
 wr=csv.DictWriter(f,fieldnames=['Relative_Path','Bytes','SHA256'],lineterminator='\n');wr.writeheader();wr.writerows(inv)
print(json.dumps({'Workbook':str(xf),'Report':str(OUT/'PHASE_06_REPORT.md'),'CSV_Files':len(csvs),'Checks':len(tests),'File_Count':len(inv),'Bytes':sum(r['Bytes'] for r in inv)},indent=2))

