"""Finalize Phase7 review documentation after successful artifact/preservation validation."""
import csv,hashlib,json,zipfile
from collections import Counter
from pathlib import Path
from openpyxl import load_workbook
import re
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).parent;TAG='Phase_07_Validation';C=ROOT/'datasets/03_Cleaned_Data'/TAG
def rd(p):return json.loads(p.read_text(encoding='utf-8'))
tests=rd(OUT/'VALIDATION_RESULTS.json');assert all(r['Result']=='PASS' for r in tests)
integ=rd(OUT/'INPUT_INTEGRITY_RESULTS.json');assert all(r['Result']=='UNCHANGED' for r in integ)
metrics=rd(C/'Completeness_D012_D018.json');review=rd(OUT/'REVIEW_METRICS.json');rows=rd(C/'Claims_Reviewed.json')
issues=rd(C/'Issues_Reinvestigated.json');bank=rd(C/'Bank_Identity_Class.json');cohort=rd(C/'Original_Cohort_Mapping.json')
changes=rd(C/'Status_Changes.json');rr={r['Record_ID']:r for r in rows}
downgraded=sum(r['Before_Status']=='VERIFIED' and r['After_Status']!='VERIFIED' and not rr[r['Record_ID']]['Duplicate_Of'] for r in changes)
fresh=rd(ROOT/'datasets/01_Official_Sources'/TAG/'SOURCE_MANIFEST.json');http=Counter(str(s.get('HTTP_Status','REQUEST_FAILED')) for s in fresh)
def nk(v):return re.sub('[^a-z0-9]','',str(v).lower())
supp=[]
inputs=[('PHASE4_FIELD_GAPS','Phase_04_Major_Banks','missing_fields.json'),('PHASE5_FIELD_GAPS','Phase_05_Digital_Banks','Product_Field_Gaps.json'),
 ('PHASE3_BANK_REQUIREMENTS','Phase_03_Rural_Cooperative','requirements_matrix_441.json'),('PHASE2_BANK_REQUIREMENTS','Phase_02_BSP','phase1_gap_followup.json')]
for cohort_name,folder,fn in inputs:
 records=rd(ROOT/'datasets/03_Cleaned_Data'/folder/fn)
 for i,g in enumerate(records,1):
  pid=g.get('Product ID',g.get('Product_ID'));bid=g.get('Bank ID',g.get('Bank_ID'));field=g.get('Required Field',g.get('Field',g.get('Requirement')))
  support=[r for r in rows if pid and r['Product_ID']==pid and r['Bank_ID']==bid and nk(r['Field'])==nk(field) and r['Phase7_Status']=='VERIFIED' and not r['Duplicate_Of']]
  supp.append({'Review_ID':cohort_name+'-'+str(i),'Cohort':cohort_name,'Bank_ID':bid,'Product_ID':pid,'Requirement_Or_Field':field,
  'Prior_Status':g.get('Gap Status',g.get('Status',g.get('Closure'))),'Supporting_Record_IDs':'; '.join(r['Record_ID'] for r in support),
  'Assessment':'SCOPED_PUBLISHED_SUPPORT_FOUND_COLLECTION_REQUIREMENTS_STILL_REVIEWED' if support else 'REASSESSED_UNRESOLVED_NO_EXACT_PRODUCT_FIELD_PROOF',
  'Closure_Limit':'Named-product field support does not certify current terms/effective dates; bank requirements and product-launch dates are not inferred from unrelated claims.',
  'Original_Entry_JSON':json.dumps(g,ensure_ascii=False),'Review_Date':'2026-11-29'})
(C/'Additional_Prior_Gap_Review.json').write_text(json.dumps(supp,ensure_ascii=False,indent=2),encoding='utf-8')
with (C/'Additional_Prior_Gap_Review.csv').open('w',encoding='utf-8',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=list(supp[0]),lineterminator='\n');writer.writeheader();writer.writerows(supp)
assert Counter(r['Cohort'] for r in supp)=={'PHASE4_FIELD_GAPS':1304,'PHASE5_FIELD_GAPS':114,'PHASE3_BANK_REQUIREMENTS':441,'PHASE2_BANK_REQUIREMENTS':343}
xf=OUT/'PHASE_07_VALIDATION.xlsx';book=load_workbook(xf)
if 'Additional_Prior_Gaps' in book.sheetnames:del book['Additional_Prior_Gaps']
ws=book.create_sheet('Additional_Prior_Gaps');ws.append(list(supp[0]))
for r in supp:ws.append(list(r.values()))
for line in ws:
 for cell in line:
  if isinstance(cell.value,str):cell.data_type='s'
ws.freeze_panes='A2';ws.auto_filter.ref=ws.dimensions;book.save(xf);book.close()
book=load_workbook(xf,read_only=True,data_only=False)
actual=[list(r) for r in list(book['Additional_Prior_Gaps'].values)[1:]]
assert actual==[[None if v=='' else v for v in r.values()] for r in supp];book.close()
with (C/'Additional_Prior_Gap_Review.csv').open(encoding='utf-8',newline='') as f:csvsupp=list(csv.DictReader(f))
assert len(csvsupp)==len(supp) and all(all(ar[k]==('' if v is None else str(v)) for k,v in ex.items()) for ar,ex in zip(csvsupp,supp))
(OUT/'SUPPLEMENTAL_REVIEW_VALIDATION.json').write_text(json.dumps({'Cohort_Counts':dict(Counter(r['Cohort'] for r in supp)),
 'Source_Record_Support':'Exact product+field+Phase7VERIFIED only; no inferred product effective dates','Excel_Readback':'PASS','UTF8_CSV_Readback':'PASS'},indent=2),encoding='utf-8')
report=f"""# Phase 07 — Services and Products Verification and Validation

Review date: **29 November 2026, Asia/Taipei**.

Phase7 review and artifact validation are complete. The combined dataset is **not fully verified or approved for operational import**. Supported published claims, unresolved evidence, unavailable services, historical records and financial conflicts remain separately identified. Original monetary values and prior files were preserved.

## Deliverables and scope

- [PHASE_07_VALIDATION.xlsx](PHASE_07_VALIDATION.xlsx)
- [Validation CSV/JSON tables](../../03_Cleaned_Data/Phase_07_Validation/)
- [Actual validation results](VALIDATION_RESULTS.json)
- [Before-and-after input integrity](INPUT_INTEGRITY_RESULTS.json)
- [File inventory](FILE_INVENTORY.csv)

The review covers **49 canonical banks, 716 product identities/references, {len(rows):,} combined claim rows, 2,496 service-evidence rows and 910 prior source entries**. The product total includes retained legacy references; it is not a count of fully verified active products.

All **{len(issues):,} consolidated prior finding/group entries**, plus **{len(supp):,} additional earlier per-field/bank-requirement entries**, received a recorded reassessment. Cohorts overlap and must not be interpreted as that many unique missing banking facts.

## Verification standard and results

A populated field, valid-looking product ID, HTTP200 or source URL is insufficient. A Phase7 VERIFIED claim requires:

1. Recognized subject-bank or regulator source authority.
2. Matching archived source SHA256.
3. A resolvable bounded line, table, PDF-page or public-JSON locator.
4. Support for the stated value in that context.
5. Supported product identity, or a legitimate explicitly bank-scoped record.
6. Explicitly supported rate period for interest-rate claims.
7. No retained source contradiction or unresolved semantic qualification.

Alternate collected official sources are checked for product identity when the primary source is insufficient. Numeric token boundaries are enforced: extraction line numbers and a shorter percentage embedded inside a larger number cannot verify a rate. Unresolved PDF matrix-column alignment remains a review requirement.

VERIFIED means **supported officially published claim**, not independently certified present availability, customer eligibility or a guaranteed currently bookable rate. All rows remain staging-only for operational release.

| Phase7 state, excluding exact duplicates | Records |
|---|---:|
"""
for st,n in review['Status'].items():report+=f"| {st} | {n:,} |\n"
report+=f"""
**{downgraded:,} unique claims previously labelled VERIFIED** were downgraded or qualified after the stricter evidence/semantic checks. This does not establish that every statement is false: some need manual visual alignment, a more precise locator, original-term clarification, supported identity or a disclosed rate period. Both original and revised states are retained in Claims_Reviewed and Status_Changes.

UNRESOLVED is not “unavailable.” NOT_PUBLICLY_DISCLOSED is not zero. NOT_APPLICABLE is not a guessed non-offer. Temporary/unlaunched service conditions are recorded separately in Service_Review.

## Bank identities and classifications

The preserved official public BSP institution response contains explicit institution IDs, titles and classification codes for all49 canonical identities. The archive was captured on **27 November2026**, with directory-record maintenance metadata dated23November2026. These dates are not license-issuance or product-effective dates.

Fresh public GETs of the BSP institution and classification-code endpoints returned **403**. The report therefore distinguishes the preserved official evidence from live re-verification. Directory membership alone does not establish current operation or service availability.

| Bank ID | Canonical classification | Archived official BSP classification | Disposition |
|---|---|---|---|
"""
for b in bank:
 if b['Classification_Result']!='MATCH':report+=f"| {b['Bank_ID']} | {b['Canonical_Classification']} | {b['BSP_Classification']} | Conflict retained; master unchanged |\n"
report+="""
The four discrepancies concern Asia United Bank, Bank of Commerce, EastWest Bank and Philtrust Bank. Bank_Identity_Class retains both values, official institution IDs and source references. No reclassification or master update was applied.

The preserved public BSP response is [available locally](../../../database/phase9/phase9a/evidence/bsp_institutions_public.json). No bank operation, branch, product or fee claim is verified merely from this identity evidence.

## Outstanding-issue reinvestigation

| Cohort | Entries reassessed |
|---|---:|
"""
for k,n in review['Issue_Cohorts'].items():report+=f"| {k} | {n:,} |\n"
report+="""
The 13,410 Phase1 field findings remain individually traceable. Historical/raw and control findings are labelled as such; they are not falsely closed as current financial facts. A new bank-level source cannot close a missing field on a different original product or contract.

Additional_Prior_Gaps separately reassesses all1,304 Phase4 missing-field entries,114 Phase5 field gaps,441 Phase3 bank-requirement entries and343 Phase2 bank follow-ups. Exact product/field support is linked where available; product-launch dates are never inferred from rate dates. These overlapping earlier registers do not enlarge the consolidated D018 log denominator. Supplemental CSV/Excel read-back results are retained separately.

The 160 unresolved product-mapping entries remain unforced. The69 original loan “Category Disclosure” rows remain bank/category evidence, rather than invented named loan contracts. Prior11 conflict groups are retained and reassessed; other issue registers and semantic qualifications can overlap them.

Key outcomes:

- **BPI Jumpstart:** the official source has separate “Jumpstart” and “Jumpstart Savings” sections. One uses SOA through the BPI app with PHP3,000 initial/maintaining balance; the other identifies a debit-card variant with PHP100 initial/PHP1,000 maintaining balance and a qualified waiver. Both IDs are retained without a duplicate merge or a universal-balance assertion.
- **FICOnnect:** remains a newsletter archive, not a banking application; the excluded identity is not restored to the product catalog.
- **Rural/cooperative conflicts:** BDA maintaining-balance contradictions, Producers bank/BSP transfer-fee differences, responsive microfinance tariffs and inconsistent account-document checklists remain qualified. A source page containing copied vehicle/business wording does not certify housing-loan terms.
- **Maya/UNO/GoTyme/UnionDigital:** conflicting fee, ceiling, crediting and eligibility disclosures remain separated. A loan referral or pending integration is not an active own-loan offering or completed merger.
- **Historical/promotional records:** explicit expired periods remain historical; marginal promo tiers, bonus increments, monthly add-on rates, APR and EIR are not conflated.
- **#UNOeasy gap:** the official UNO FAQ names a sales-finance product absent from the combined catalog. It is recorded as a new coverage gap, with no fabricated product ID, financial contract or exhaustive-catalog completion claim.

Supporting sources include [BPI's official deposit-rate page](https://www.bpi.com.ph/personal/bank/deposits/deposit-rates-savings-and-checking) and [UNO's official FAQ](https://www.uno.bank/FAQs/). Exact archived sections and current review captures are referenced in the workbook and evidence folder.

## Official URL checks and source limitations

"""
report+=f"""**{len(fresh)} fresh public GET attempts** cover46 issue-linked URLs and the two BSP endpoints. Response status distribution: {dict(http)}. Every attempt, redirect, response bytes/hash or failure is retained in the Phase7 source manifest.

The910 prior source entries additionally received syntax, recognized-authority, archive-hash and claim-locator review. A row explicitly says whether its check is archived-evidence review or a fresh public GET; no blanket claim that every URL was freshly reachable is made.

HTTP200 shells and loading/error bodies do not verify terms.404/403/timeouts do not establish that a bank lacks the service. Some financial values remain unresolved because official sources themselves conflict or omit effective dates/customer scope.

## Updated completeness: D012–D018

The original Phase1 field profiles and substantive-cell classifier were replayed exactly against the original workbook. Normalized unknown enum codes are treated as unknown. Presence and supported-field completeness are separate.

**Presence** = substantive cells / explicit profile cells. **Supported fields** additionally satisfy the relevant Phase7 support criteria. They are not overall bank truth scores. Source metadata, confirmed review dates and structural fields have their own scopes.

| Requirement / dataset | Phase1 field presence | Phase7 field presence | Phase7 supported fields | Phase7 cells: substantive / denominator | Row universe: Phase1 → Phase7 |
|---|---:|---:|---:|---:|---:|
"""
for m in sorted(metrics,key=lambda m:(m['Requirement'],m['Dataset'])):
 report+=f"| {m['Requirement']} / {m['Dataset']} | {m['Phase1_Field_Completeness']:.2%} | {m['Phase7_Field_Completeness']:.2%} | {m['Phase7_Source_Supported_Completeness']:.2%} | {m['Phase7_Substantive_Cells']:,}/{m['Phase7_Profile_Denominator']:,} | {m['Phase1_Rows']} → {m['Phase7_Rows']} |\n"
report+="""
The new product, loan, financial-fact and record-to-source universes are more granular and larger. Their percentage changes are not like-for-like estimates of total offered-product completion. The two49-bank decision matrices retain fixed bank/profile denominators. No complete universe of offered products, rate tiers or fees is known, so no exhaustive-catalog percentage is invented.

D018 measures the field completeness of the consolidated422 validation-log/group entries. The13,410 detailed Phase1 cell findings are separately reassessed rather than duplicated into that log denominator. A reviewed unresolved disposition is not a closed financial issue; supported closure fields are intentionally sparse. Artifact test pass rate and issue-review coverage are separate from D018 data completeness.

### Fixed original-cohort mapping comparison

| Dataset | Fixed denominator | Phase1 structural links | Phase7 structural links | Phase7 identity-supported links |
|---|---:|---:|---:|---:|
"""
for m in cohort:report+=f"| {m['Dataset']} | {m['Fixed_Original_Denominator']} | {m['Phase1_Structural_Links']} ({m['Phase1_Mapping_Rate']:.2%}) | {m['Phase7_Structural_Links']} ({m['Phase7_Structural_Mapping_Rate']:.2%}) | {m['Phase7_Identity_Supported_Links']} ({m['Phase7_Identity_Supported_Mapping_Rate']:.2%}) |\n"
report+="""
Mapping is not verification of the financial value. Ambiguous aggregate links withdrawn in Phase6 remain withdrawn. Bank/rail/client and issuer fees are not forced onto individual deposit/card products.

## Database compatibility

Static inspection used the existing schema-only SQL definition. Isolated in-memory SQLite tests validated all bank/product/claim PK/FK relationships and confirmed rejection of duplicate keys, unknown products and cross-bank product ownership. This is a logical relationship test, **not live MySQL/MariaDB engine or deployment certification**.

Field widths fit the inspected target limits. Direct import is still blocked by explicit adapter/review requirements:

- Annual/monthly/unknown rate-period enum translation, retaining other periods and original bases without conversion.
- Mapping of disclosure, conflict, historical and unresolved states without promoting them to operational VERIFIED.
- Nullable scoped mappings, registered source-file/batch records, actual CSV row numbering and string-to-BIGINT evidence crosswalks.
- Exact dates only in SQLDATE columns; partial/undisclosed dates remain NULL with original precision.
- The controlled-evidence schema's reviewer, review-date and validity requirements. No reviewer or validity deadline was invented.
- Reconciliation of the canonical/BSP classification differences before any master update.

No credentials, live SQL, database writes, imports or schema changes were used.

## Artifact testing and integrity

"""
report+=f"""**{len(tests)}/{len(tests)} checks passed.** Actual results are included in [JSON](VALIDATION_RESULTS.json), [CSV](VALIDATION_RESULTS.csv) and the workbook.

Checks cover original-value preservation, every prior issue cohort, canonical and product keys, same-bank ownership, verified-evidence gates, number/period boundaries, historical status, exact Phase1 baseline replay, completeness arithmetic, original mapping denominators, isolated relational tests, every CSV/Excel value, UTF-8 encoding, literal text/no formulas, and XLSX ZIP integrity. Numerical comparison allows only Excel floating-point representation tolerance; original monetary values were not revised.

All **{len(integ)} protected input files** retain their pre-review hashes, including the original workbook, Phase1–6 evidence/outputs, canonical reference, saved schema and selected public identity-reference files.

## Organization and remaining work

The Phase7 folders under01_Official_Sources and02_Raw_Extracted_Data retain public source attempts and evidence.03_Cleaned_Data contains all validation CSV/JSON tables;04_Verified_Data contains the supported-published-claim view.05_Validation_Reports contains this workbook/report, scripts, tests, metrics, integrity and inventory.

Evidence shortfalls, matrix alignment, undisclosed dates, source contradictions, missing catalog coverage and unforced mappings remain explicit follow-up work. The data must not be described as fully verified or directly import-ready. No application files, original datasets or live records were changed. No following phase was started.

To reproduce from retained evidence, run build_phase07.py, validate_phase07.py and finalize_phase07.py from this folder using Python -B. Source collection is separate and is not repeated by those commands.
"""
(OUT/'PHASE_07_REPORT.md').write_text(report,encoding='utf-8')
xf=OUT/'PHASE_07_VALIDATION.xlsx'
with zipfile.ZipFile(xf) as z:assert z.testzip() is None
inventory=[]
for stage in ['01_Official_Sources','02_Raw_Extracted_Data','03_Cleaned_Data','04_Verified_Data','05_Validation_Reports']:
 for p in sorted((ROOT/'datasets'/stage/TAG).rglob('*')):
  if p.is_file() and p.name not in ['FILE_INVENTORY.csv','FILE_INVENTORY.json'] and '__pycache__' not in p.parts:
   inventory.append({'Relative_Path':p.relative_to(ROOT).as_posix(),'Bytes':p.stat().st_size,'SHA256':hashlib.sha256(p.read_bytes()).hexdigest()})
(OUT/'FILE_INVENTORY.json').write_text(json.dumps(inventory,indent=2),encoding='utf-8')
with (OUT/'FILE_INVENTORY.csv').open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=['Relative_Path','Bytes','SHA256'],lineterminator='\n');w.writeheader();w.writerows(inventory)
print(json.dumps({'Workbook':str(xf),'Report':str(OUT/'PHASE_07_REPORT.md'),'Checks':len(tests),'Verified_Unique':review['Status']['VERIFIED'],'Protected_Inputs':len(integ),'Files':len(inventory)},indent=2))

