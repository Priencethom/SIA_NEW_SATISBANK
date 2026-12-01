"""Generate Phase 2 narrative from validated artifacts; no database or app access."""
import json
from pathlib import Path
P=Path(__file__).resolve().parent
R=P.parents[2]
def load(p):return json.loads(p.read_text(encoding='utf-8'))
s=load(P/'RUN_SUMMARY.json');fields=load(P/'FIELD_COMPLETENESS.json')
C=R/'datasets/03_Cleaned_Data/Phase_02_BSP'
coverage=load(C/'canonical_bank_coverage.json');unmatched=load(C/'unmatched_institutions.json')
text="""# PHASE 02 — BSP Services and Products Data Collection
Project: SatisBank 2.0  
Report finalized: 29 November 2026, Asia/Taipei  
Source retrieval: 28 November 2026, Asia/Taipei  
Status: **Research collection complete with documented exceptions. No import or final dataset release.**

## Outcome

All pages of the three requested public BSP PDFs were downloaded and extracted: 7 BDA pages, 3 demand-deposit pages and 4 transfer-fee pages. Direct download of the requested credit-card page returned HTTP 403. Its publicly readable browsing-tool text was archived separately and reconstructed into source-referenced records; the denied HTML response is not the original credit-card table.

The Phase 1 audit and immutable 49-bank master reference were used. All 343 bank-by-requirement gaps are carried forward, with original values/references/priorities and Phase 2 support. This evidence does not close D012–D018 or authorize import. No original workbook, application file or live database was edited.

## Sources and dates

| Source | Snapshot | Scope | Access |
|---|---|---|---|
| [BDA list](https://www.bsp.gov.ph/Lists/Directories/Attachments/18/BDA.pdf) | Q2 2026, quarter precision | Named basic deposit account product bundles | HTTP 200; original PDF |
| [Demand-deposit list](https://www.bsp.gov.ph/Lists/Directories/Attachments/6/demand.pdf) | 30 June 2026 | Thrift/rural/cooperative regulatory list membership | HTTP 200; original PDF |
| [Transfer fees](https://www.bsp.gov.ph/PaymentAndSettlement/Fees.pdf) | 31 October 2026; source compilation 12 November 2026 | PESONet/InstaPay, individual/corporate | HTTP 200; original PDF |
| [Credit-card table](https://www.bsp.gov.ph/Pages/InclusiveFinance/TableOfFeesAndCharges.aspx) | No clear whole-table as-of/publication date; embedded 2021 effective dates | Undated fee/product/program reference | HTTP 403; public web text fallback |

Publication dates were not inferred. As-of, source compilation, publication, individual effective-date literals and access date are separate. HTTP Last-Modified and PDF creation metadata are not treated as publication/effective dates. Q2 remains quarter precision. The download manifest records original URLs, resolved URLs, headers, sizes and SHA-256 hashes.

Supplemental official pages were read only for identity/context, archived in raw/SUPPLEMENTAL_IDENTITY_web.txt:
- The master-listed [Malayan website](https://www.malayanbank.com/Home.html) identifies Malayan Savings Bank, supporting that documented alias. The canonical legal-name discrepancy remains unchanged.
- The [official PNB product page](https://www.pnb.com.ph/card/pnb-ze-lo-mastercard) corroborates the PNB Ze-Lo name in the aligned PNB ABC column.
- The [official Maybank cards page](https://www.maybank.com.ph/en/personal/cards/credit-cards.page) supports the MPI/Maybank product context.
- An [alternate BSP card attachment](https://www.bsp.gov.ph/Pages/InclusiveFinance/CreditCardInterestRates_attachment.aspx) has differing legacy values. It was inspected for context, not merged as a replacement current tariff.

No third-party banking rates were used. No access control or bot challenge was bypassed. Initial sandbox socket denials were environment restrictions, not source inaccessibility; successful retried PDF requests are recorded separately.

## Extracted population and bank coverage

| Dataset | All records | Matched records | Canonical banks / 49 | Bank evidence coverage |
|---|---:|---:|---:|---:|
"""
for m in s['metrics']:text+=f"| {m['Dataset']} | {m['Records']} | {m['Matched_Records']} | {m['Canonical_Banks']}/49 | {m['Bank_Coverage']:.2%} |\n"
none=[r['Bank_ID']+' '+r['Bank'] for r in coverage if not(r['BDA_Rows'] or r['Demand_Rows'] or r['Transfer_Cells'])]
text+="""
The transfer population is 111 institution rows × 4 cells = 444, with page counts 33, 24, 30 and 24. Some institutions appear in multiple sections; these records are intentionally retained. The 136 matched cells include explicitly unavailable combinations. The card population is 26 data rows × 18 issuer columns = 468 cells, including N/A and blank cells; issuer presence does not establish current fee coverage.

"""
text+=f"Dated PDF evidence covers **46/49** canonical banks in at least one source. No matched dated evidence was found in these PDFs for **{'; '.join(none)}**. This is not proof of service non-offer.\n\n"
text+=f"Unmatched data contains **{len(unmatched)} source/name pairs**: "+', '.join(f"{t} {sum(r['Source']==t for r in unmatched)}" for t in ['BDA','DEMAND','TRANSFER','CARD'])+". These include institutions outside the 49-bank scope and unresolved identities. Fuzzy candidate IDs are review suggestions, never accepted matches.\n"
text+="""
### Field completeness, product mapping and verification

These selected field-presence rates describe substantive source content, not financial accuracy, currentness or full Phase 1 completion.

| Source / field | Present / denominator | Presence |
|---|---:|---:|
"""
for r in fields[:13]:text+=f"| {r['Dataset']} — {r['Field']} | {r['Substantive_Cells']}/{r['Denominator']} | {r['Rate']:.2%} |\n"
text+="""
BDA contacts and links include old links, social/contact pages and occasional non-email text in the email column. Presence does not mean verified deliverability or a current official product page. Entry 82 has bank/product column overflow; the raw cells and rendered crop preserve this defect.

All records have URL, archive hash, access date and PDF page or web-line reference: 100% provenance attachment, **not** 100% current financial verification. Whole-document publication/effective dates are unknown. Existing Product_ID linkage is 0. Source product bundles and issuer aggregates were not split into invented products or matched across banks.

Card cells comprise 282 published text values, 11 explicit none/waiver statements, 99 N/A, 71 blanks and 5 image-containing cells. Substantive text is 293/468 = 62.61%, excluding N/A, blank and image-containing cells. All card data is undated/currentness unverified; current verified card-fee coverage is 0/49 banks. Exact source wording, mixed currencies, periods, conditions and explicit dated clauses remain in the cleaned records. Monthly/add-on credit-card rates were not converted into annual deposit rates. Four cells retain explicit 2021 effective-date literals separately, without assuming a whole-table effective date.

The Phase 1 baseline completeness figures are reproduced unchanged in Phase1_Baseline_Metrics; collected evidence was not retroactively counted as filled or verified original cells.

## Matching and interpretation

Names match exact normalized canonical names or documented lexical/contextual aliases. Punctuation, case and explicit RB/Corp variants are normalized; fuzzy similarity is not accepted. Contextual card aliases indicate bank-level association, not exact legal issuer, acquired portfolio or present-day offering certification.

BDO Network/BDO Unibank, BPI Direct BanKO/BPI, RCBC Microbank/RCBC, Maya Bank/Maya Philippines EMI, and rural/digital MariBank stay separate. Citibank and Robinsons card fees are not inherited by UnionBank or BPI.

The demand-deposit list is regulatory evidence that BSP lists an institution with demand deposits as of the source date. It is not a bank-specific grant instrument, grant date, named retail checking product, current offer or local branch proof. Universal/commercial/digital banks are outside its bank-type scope, so absence is not lack of authorization.

The BDA list supplies product-name bundles as of Q2. Its opening-amount cap, no-maintaining-balance and no-dormancy statements are stored separately as category definitions, not invented exact PHP100 opening deposits or independently confirmed tariffs for each bank.

### Transfer fee interpretation and exceptions

The PDF headers were visually checked: **Individual PESONet; Individual InstaPay; Corporate PESONet; Corporate InstaPay**. All 32 footnotes are preserved and attached to source rows.

All 444 cells comprise 119 FREE, 136 fixed fees, 44 conditional ranges, 144 service-unavailable statements and 1 malformed numeric value. No receiver-only cell occurs in this extracted snapshot; the asterisk legend and parser preserve that distinct state. FREE retains numeric zero with its conditions. Unavailable, receiver-only, missing and malformed values do not become zero. Dollar symbols in unmatched institutions are not assumed USD.

The matched subset contains 69 FREE, 22 fixed, 20 ranges and 25 unavailable cells. After holding six corporate exception cells, **130 matched dated cells** enter source-evidence staging. Those 130 include 25 unavailable cells; they are not 130 available services.

| Issue | Source reference | Treatment |
|---|---|---|
| GoTyme corporate contradiction | Page 2 waived section says unavailable; conditional section says FREE / PHP0–9 | Retain all four corporate cells/sections; hold until clarified |
| Maya corporate qualification | Page 2 table amounts coexist with footnote 7 free-until-further-notice wording | Hold both corporate cells from single-tariff interpretation |
| JP Morgan malformed number | Page 2 prints 110..00 | Preserve original; numeric bounds null |
| BPI legacy BDA link | Page 1 names BPI with merger footnote, old Robinsons product/contact | Map printed BPI institution, hold current product confirmation; no other fee inheritance |
| BDA entry 82 column overflow | Page 3 bank name extends across product cell | Raw retained, rendered crop provided, unmatched; no invented legal-name correction |

26 banks have nonconflicting outgoing PESONet disclosure evidence and 27 have outgoing InstaPay evidence. These are dated rail/client disclosures, not current account eligibility or local-branch availability. Repeated fee sections are not deduplicated. Footnote-based waivers and channel/transaction/account conditions remain visible.

## D012–D018 follow-up

| Requirement | Evidence collected | Still unresolved |
|---|---|---|
| D012 Services | BDA names and digital rail/client disclosures; demand listing separately regulatory | Current complete service matrix and channel/customer/local applicability |
| D013 Loans | Undated card installment/program text only | Current named loan products, amounts, terms, eligibility, security and fees |
| D014 Catalog | BDA name bundles and undated card-product references | Existing Product_ID mapping and current product-specific records |
| D015 Interest | Undated card-rate statements only | Current deposit/loan rates, bases, exact products and effective dates |
| D016 Fees / balances | Dated transfer cells/conditions, general BDA definitions, undated card fees | Corporate exceptions, bank-specific minimum/ADB balances and current product fee sheets |
| D017 Provenance | Original PDFs, hashes, dates, pages/lines and raw positions | Publication/effective dates and current bank confirmation |
| D018 Validation | Extraction, row, identity, numeric, workbook and file-integrity checks | Manual review of held data and separately approved integration |

All 49 banks and 343 bank-requirement rows appear in the workbook and cleaned JSON/CSV. No source absence became an invented No response.

## Per-bank evidence

BDA means product-name bundles; Demand means regulatory listing rows; Transfer includes unavailable and repeated-section fee cells; Card means undated reference cells. Zero is no match in this collection, not non-offer.

| Bank ID | Canonical bank | BDA | Demand | Transfer | Card |
|---|---|---:|---:|---:|---:|
"""
for r in coverage:text+=f"| {r['Bank_ID']} | {r['Bank']} | {r['BDA_Rows']} | {r['Demand_Rows']} | {r['Transfer_Cells']} | {r['Card_Undated_Cells']} |\n"
text+="""
## Saved artifacts

All paths are relative to New_Satisbank. Each stage uses its own Phase_02_BSP subfolder.

| Stage | Contents |
|---|---|
| datasets/01_Official_Sources/Phase_02_BSP/ | Original PDFs, denied HTML response, retrieval manifest, environment-denial log, rendered images |
| datasets/02_Raw_Extracted_Data/Phase_02_BSP/ | All PDF text/tables/word positions/metadata, raw rows, complete footnotes, public card fallback, identity context, source evidence |
| datasets/03_Cleaned_Data/Phase_02_BSP/ | Facts, held/unmatched records, identity aliases, 49-bank matrix and 343 follow-ups in JSON/CSV |
| datasets/04_Verified_Data/Phase_02_BSP/ | Restrictively labelled dated evidence staging only; not approved current or final data |
| datasets/05_Validation_Reports/Phase_02_BSP/ | PHASE_02_BSP_DATA.xlsx, PHASE_02_REPORT.md, metrics/integrity/validation files, offline scripts and inventory |

The 04 evidence subset has 19 BDA rows, 16 regulatory demand rows and 130 transfer cells. BPI legacy-linked BDA, all undated cards, GoTyme/Maya corporate exceptions and malformed values remain outside that subset. The existing stage name does not imply approval to release/import. No 07_Final_Dataset files were changed.

The workbook has 21 sheets, filters, frozen headers and wrapped literal source strings; no formulas. JSON preserves original strings. Excel-compatible CSV uses UTF-8 BOM and apostrophe protection for leading formula characters.

## Validation and integrity

"""
text+=f"**{s['passes']} checks passed; {s['fails']} failed.** Checks include contiguous source row sequences, page counts, four-column fee reconciliation, 18-issuer card alignment, all 32 footnotes, FREE/null/range semantics, exception holds, legal-entity separation, canonical IDs, provenance, 343 follow-ups, input hashes and workbook CRC/row/literal-string readback. See VALIDATION_RESULTS.json and independent FINAL_VALIDATION.json.\n\n"
text+="""
The independent final readback passed another 23 checks, giving **56 passing checks in total, zero failed**. The inventory contains 99 source/output/script artifacts plus the two inventory files; hashes are verified after inventory creation. Run validate_phase02.py last after any artifact regeneration.

All four pre-recorded inputs retain exact bytes and SHA-256: original E workbook, Phase 1 master reference, Phase 1 audit workbook and Phase 1 report. The original-workbook backup also matches the original, both SHA-256:
5fd29be9519c779d31864dbd6ad7bf08b00cb9b4146483a58ce777c34b21c347.

No application module was initialized, DB connection made or SQL executed. No live database record/schema change was made by this task. This is an offline input-integrity check, not a claim that a live database baseline was independently queried. Application files and original datasets were not edited; task writes are confined to new Phase_02_BSP artifacts.

PDF parsing used pdfplumber 0.11.8 in an isolated temporary tool directory. App dependency files were not changed; the base environment still reports Pillow 12.2.0. PDF color-resource warnings did not prevent extraction/rendering; source counts and key headers were checked.

## Reproduction and limitations

Use archived sources and hashes, since BSP can replace same-URL documents. The scripts operate offline:
1. extract_public_pdfs.py --tool-dir <isolated pdfplumber directory> reconstructs PDF raw text/tables/images.
2. collect_phase02.py rebuilds cleaned data, evidence subsets, workbook and checks from archived raw files.
3. write_phase02_report.py rebuilds this narrative.
The file inventory lists every Phase_02_BSP artifact with relative path, bytes and SHA-256, excluding its own self-hash.

The public card fallback is text, not original HTML; image contents remain unresolved. Unmatched institutions are not inserted into the master. No currentness, missing product facts, product-specific minimum balances or current card/loan/deposit rates were fabricated.

Current official bank product/fee sheets and clarification of GoTyme/Maya qualifications remain collection work. No live import, overwrite, schema migration or subsequent phase was started.
"""
(P/'PHASE_02_REPORT.md').write_text(text,encoding='utf-8')
print('Report written:',len(text),'characters')
