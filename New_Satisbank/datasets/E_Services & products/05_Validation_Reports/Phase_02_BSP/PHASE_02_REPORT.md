# PHASE 02 — BSP Services and Products Data Collection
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
| BDA products | 172 | 20 | 20/49 | 40.82% |
| Demand regulatory listing | 159 | 16 | 16/49 | 32.65% |
| Transfer fee cells | 444 | 136 | 29/49 | 59.18% |
| Undated card cells | 468 | 338 | 13/49 | 26.53% |

The transfer population is 111 institution rows × 4 cells = 444, with page counts 33, 24, 30 and 24. Some institutions appear in multiple sections; these records are intentionally retained. The 136 matched cells include explicitly unavailable combinations. The card population is 26 data rows × 18 issuer columns = 468 cells, including N/A and blank cells; issuer presence does not establish current fee coverage.

Dated PDF evidence covers **46/49** canonical banks in at least one source. No matched dated evidence was found in these PDFs for **SB-001 ASENSO Rural Bank of Bautista; SB-003 Banco Sual; SB-037 Rural Bank of Bolinao**. This is not proof of service non-offer.

Unmatched data contains **375 source/name pairs**: BDA 152, DEMAND 142, TRANSFER 76, CARD 5. These include institutions outside the 49-bank scope and unresolved identities. Fuzzy candidate IDs are review suggestions, never accepted matches.

### Field completeness, product mapping and verification

These selected field-presence rates describe substantive source content, not financial accuracy, currentness or full Phase 1 completion.

| Source / field | Present / denominator | Presence |
|---|---:|---:|
| BDA source fields — Source_Bank | 172/172 | 100.00% |
| BDA source fields — Product_Name | 172/172 | 100.00% |
| BDA source fields — Contact | 170/172 | 98.84% |
| BDA source fields — Email | 164/172 | 95.35% |
| BDA source fields — Product_Source_Links | 82/172 | 47.67% |
| Demand source fields — Source_Bank | 159/159 | 100.00% |
| Demand source fields — Source_Number | 159/159 | 100.00% |
| Demand source fields — Section | 159/159 | 100.00% |
| Transfer source fields — Source_Bank | 444/444 | 100.00% |
| Transfer source fields — Client | 444/444 | 100.00% |
| Transfer source fields — Rail | 444/444 | 100.00% |
| Transfer source fields — Fee_Original | 444/444 | 100.00% |
| Card source cells — Value_Original | 293/468 | 62.61% |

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
| SB-001 | ASENSO Rural Bank of Bautista | 0 | 0 | 0 | 0 |
| SB-002 | Asia United Bank | 0 | 0 | 4 | 26 |
| SB-003 | Banco Sual | 0 | 0 | 0 | 0 |
| SB-004 | Bank of Commerce | 0 | 0 | 4 | 26 |
| SB-005 | Bayanihan Bank | 1 | 0 | 0 | 0 |
| SB-006 | BDO Network Bank | 0 | 0 | 4 | 0 |
| SB-007 | BDO Unibank | 0 | 0 | 4 | 26 |
| SB-008 | BHF Rural Bank | 1 | 0 | 0 | 0 |
| SB-009 | BPI | 1 | 0 | 4 | 26 |
| SB-010 | Camiling Rural Bank | 1 | 0 | 0 | 0 |
| SB-011 | China Bank Savings | 1 | 0 | 4 | 0 |
| SB-012 | China Banking Corp. | 0 | 0 | 4 | 26 |
| SB-013 | City Savings Bank | 0 | 1 | 4 | 0 |
| SB-014 | Citystate Savings Bank | 0 | 1 | 0 | 0 |
| SB-015 | CSFirst Bank | 0 | 1 | 0 | 0 |
| SB-016 | EastWest Bank | 0 | 0 | 4 | 26 |
| SB-017 | FICOBank | 1 | 1 | 0 | 0 |
| SB-018 | GM Bank | 0 | 1 | 0 | 0 |
| SB-019 | Ilocos Consolidated Cooperative Bank | 1 | 0 | 0 | 0 |
| SB-020 | Land Bank of the Philippines | 1 | 0 | 4 | 26 |
| SB-021 | Malayan Bank | 0 | 1 | 4 | 0 |
| SB-022 | Maybank Philippines | 0 | 0 | 8 | 26 |
| SB-023 | Metrobank | 0 | 0 | 4 | 26 |
| SB-024 | Pangasinan Bank | 1 | 0 | 0 | 0 |
| SB-025 | Philippine Business Bank | 0 | 1 | 0 | 0 |
| SB-026 | Philippine National Bank | 1 | 0 | 4 | 26 |
| SB-027 | Philtrust Bank | 0 | 0 | 4 | 0 |
| SB-028 | Producers Bank | 1 | 1 | 4 | 0 |
| SB-029 | PSBank | 0 | 1 | 4 | 0 |
| SB-030 | Queen City Development Bank | 0 | 1 | 4 | 0 |
| SB-031 | RCBC | 1 | 0 | 8 | 26 |
| SB-032 | Rural Bank of Alaminos | 0 | 1 | 0 | 0 |
| SB-033 | Rural Bank of Anda | 1 | 0 | 0 | 0 |
| SB-034 | Rural Bank of Angeles | 1 | 1 | 4 | 0 |
| SB-035 | Rural Bank of Balungao | 1 | 0 | 0 | 0 |
| SB-036 | Rural Bank of Bayambang | 1 | 0 | 0 | 0 |
| SB-037 | Rural Bank of Bolinao | 0 | 0 | 0 | 0 |
| SB-038 | Rural Bank of Central Pangasinan | 1 | 1 | 0 | 0 |
| SB-039 | Rural Bank of Mangaldan | 1 | 1 | 4 | 0 |
| SB-040 | Rural Bank of Rosario | 1 | 1 | 0 | 0 |
| SB-041 | Security Bank | 0 | 0 | 4 | 26 |
| SB-042 | Summit Bank | 0 | 1 | 0 | 0 |
| SB-043 | UnionBank | 0 | 0 | 8 | 26 |
| SB-044 | GoTyme Bank Corporation | 0 | 0 | 8 | 0 |
| SB-045 | Maya Bank, Inc. | 0 | 0 | 4 | 0 |
| SB-046 | Overseas Filipino Bank, Inc. | 0 | 0 | 8 | 0 |
| SB-047 | Tonik Digital Bank, Inc. | 1 | 0 | 4 | 0 |
| SB-048 | Union Digital Bank | 0 | 0 | 4 | 0 |
| SB-049 | UNObank, Inc. | 0 | 0 | 4 | 0 |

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

**33 checks passed; 0 failed.** Checks include contiguous source row sequences, page counts, four-column fee reconciliation, 18-issuer card alignment, all 32 footnotes, FREE/null/range semantics, exception holds, legal-entity separation, canonical IDs, provenance, 343 follow-ups, input hashes and workbook CRC/row/literal-string readback. See VALIDATION_RESULTS.json and independent FINAL_VALIDATION.json.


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
