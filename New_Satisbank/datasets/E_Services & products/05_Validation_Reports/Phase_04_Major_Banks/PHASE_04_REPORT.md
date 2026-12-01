# PHASE 04 — Universal, Commercial and Thrift Bank Services and Products

Research access date: **2026-11-29, Asia/Taipei**. Status: research collection and validation completed; **current tariff confirmation and unresolved data collection remain explicitly open**. No database import, schema change or application integration was performed.

## Deliverables

- PHASE_04_MAJOR_BANKS.xlsx: 24 sheets; 467 catalog records, 1828 claim-evidence records, 287 product/fee/rate variants and 460 bank requirement assessments.
- 1304 applicable product-field gaps or limited-source/reference-only values remain visible in Missing Fields; no unknown value was replaced by zero or a fabricated quote.
- All original bank IDs retained. All 27 Producers Bank records and IDs reused from completed Phase 3. Original 47 product references remain separately reviewable; unmatched generic/unnamed records were not overwritten.
- Raw HTML/PDF/image evidence and HTTP failures: datasets/01_Official_Sources/Phase_04_Major_Banks/. Numbered text, PDF pages/tables, raw tables, public embedded JSON and browser excerpts: datasets/02_Raw_Extracted_Data/Phase_04_Major_Banks/.
- Clean catalog, claims, variants, 460 requirement matrix, completeness, IDs, source register, gaps and identity review are provided as JSON/CSV in datasets/03_Cleaned_Data/Phase_04_Major_Banks/.
- datasets/04_Verified_Data/Phase_04_Major_Banks/SOURCE_SUPPORTED_CLAIMS.json is an evidence-supported research subset, not production-approved or independently current bank data.

## Scope and completeness

Canonical Bank Master supplies  9 Universal, 5 Commercial and 9 Thrift banks:23 total. Canonical classifications are preserved, including BDO Network Bank, Producers, PBB and CBS as thrift banks. No rural/cooperative banks are silently added to this phase.

| Metric | Numerator / denominator | Rate | Interpretation |
|---|---:|---:|---|
| Canonical bank investigation coverage | 23 / 23 | 100.0% | At least one researched catalog/evidence record; not all products or fields complete |
| Product bank-ID mapping | 467 / 467 | 100.0% | Every catalog record uses an existing canonical bank ID |
| Field disclosure capture | 852 / 2156 | 39.52% | Applicable collected product fields with substantive published source support; excludes indexed-only and unresolved quotation/checklist references |
| Claim evidence-file linkage | 1828 / 1828 | 100.0% | Source file/hash attached, including limited/datetime-qualified evidence; not independent truth/currentness verification |
| Claim substantive source evidence | 1696 / 1828 | 92.78% | Excludes indexed-only excerpts, reference-only checklists and bank-quote placeholders; dated facts remain dated |
| Explicit product effective-date disclosure | 42 / 467 | 8.99% | A captured effective date; absence remains unknown, never replaced by access date |
| Current complete product-universe coverage | Unknown | Not calculable/asserted | Not calculable: no authoritative complete present product denominator, and some bank sites are inaccessible |
| Independent present-day tariff verification | Unknown | Not calculable/asserted | Not asserted; public evidence is not a live personalized quotation or bank confirmation |

Field completeness uses applicable fields within the collected catalog. Eligibility and documentation denominators apply to loans, as requested; supplementary deposit/card documentation stays available where collected. It is a conservative disclosure-capture measure. It is **not** the percentage of all products a bank currently offers, nor a statement that every published number was independently confirmed as current. Requirement-matrix evidence presence also does not mean a requirement is fully complete.

| Bank ID | Canonical bank | Classification | Catalog records | Field disclosure capture | Requirements with some evidence /20 |
|---|---|---|---:|---:|---:|
| SB-002 | Asia United Bank | Commercial Bank | 9 | 20.51% | 8 |
| SB-004 | Bank of Commerce | Commercial Bank | 23 | 41.18% | 13 |
| SB-006 | BDO Network Bank | Thrift Bank | 16 | 2.41% | 10 |
| SB-007 | BDO Unibank | Universal Bank | 12 | 28.3% | 16 |
| SB-009 | BPI | Universal Bank | 36 | 57.41% | 18 |
| SB-011 | China Bank Savings | Thrift Bank | 22 | 8.2% | 15 |
| SB-012 | China Banking Corp. | Universal Bank | 18 | 41.03% | 13 |
| SB-013 | City Savings Bank | Thrift Bank | 9 | 28.26% | 10 |
| SB-014 | Citystate Savings Bank | Thrift Bank | 14 | 33.33% | 13 |
| SB-016 | EastWest Bank | Commercial Bank | 37 | 59.26% | 16 |
| SB-020 | Land Bank of the Philippines | Universal Bank | 20 | 72.73% | 12 |
| SB-021 | Malayan Bank | Thrift Bank | 19 | 30.1% | 15 |
| SB-022 | Maybank Philippines | Commercial Bank | 19 | 26.97% | 17 |
| SB-023 | Metrobank | Universal Bank | 30 | 65.57% | 18 |
| SB-025 | Philippine Business Bank | Thrift Bank | 17 | 13.33% | 9 |
| SB-026 | Philippine National Bank | Universal Bank | 24 | 58.7% | 10 |
| SB-027 | Philtrust Bank | Commercial Bank | 6 | 53.57% | 12 |
| SB-028 | Producers Bank | Thrift Bank | 27 | 58.14% | 16 |
| SB-029 | PSBank | Thrift Bank | 10 | 12.24% | 10 |
| SB-030 | Queen City Development Bank | Thrift Bank | 31 | 35.12% | 15 |
| SB-031 | RCBC | Universal Bank | 38 | 50.0% | 10 |
| SB-041 | Security Bank | Universal Bank | 11 | 47.06% | 16 |
| SB-043 | UnionBank | Universal Bank | 19 | 0.0% | 6 |

The direct-fetch register records 262 official URL attempts:192 archived HTTP 200 responses,48 request failures and 22 HTTP errors (14 x 403,4 x 503,4 x 404). Browser excerpts supplement retrievable official content without concealing those failures.

## Collection and interpretation rules

The workbook distinguishes savings/checking/time deposits, retail and business loans, credit/debit cards and digital services. Each record has an official source URL, access date, verification status and source evidence. Applicable dates retain disclosed precision; revision/as-of dates are identified in context, and missing effective dates stay blank. HTTP Last-Modified, image-path years and access dates are never substituted as product effective dates.

Official national product publication is separate from confirmed Pangasinan product availability. CitySavings checking-page full-branch list explicitly names Alaminos, Dagupan and Urdaneta; this is labelled official local listing, not a branch visit/current-service guarantee. Other local applicability remains a bank inquiry.

A percentage alone is not assumed annual. Monthly card finance charges, monthly loan add-on rates, annual contractual rates, annual EIR, gross/net deposit rates, full-tenor rates and conditional bonus rates are explicitly separated. Monthly card membership charges remain monthly. No rate multiplication, compounding, implied currency conversion or invented minimum balance was used.

Original downloaded bytes and SHA 256 hashes are retained. Search-index excerpts are explicitly weaker than retrieved official page content and are excluded from the source-supported subset. Browser bundles preserve every constituent excerpt/file/hash and do not imply full original-page download. All promoted claim URLs are checked against official bank domains; unrelated search results are not promoted.

## Material exceptions and remaining limitations

1. **AUB / UnionBank:** blocked main pages or JavaScript shells. Their official indexed excerpts remain indexed-only, not freshly verified tariffs. AUB credit-card tariff was downloaded separately. Legacy UnionBank FAQ transfer statements are inconsistent; do not treat them as a uniform current tariff.
2. **BDO Network Bank:** kept separate from BDO Unibank. Published 2-year TD minimumPHP 500,000 and branch-quoted rate are distinguished; POB deactivation effective 2026-08-03 is historical/inactive. No parent product inheritance.
3. **China Bank Savings:** one deposit-rate index explicitly saysJune 1, 2021. Opening feePHP 100 is distinct from an opening deposit. ASP.NET wraps main content in a form; where stripped content is empty, the preserved full text is used. Personal-loan employed eligibility conflicts with a self-employed document checklist; bank confirmation is required.
4. **PBB:** posted rate week 2026-11-23–27 ended before the access date. Its gross/net matrices are retained as an expired posting; no current quote or unstated annual basis is inferred.
5. **PNB:**7 page conversion notice published 2025-06-13, effective 2025-08-15. Six table pages were visually inspected. FROM/TO columns and opposite migrations for different affected groups are preserved. Historical personal/corporate values are not flattened into one current requirement. Card tariff is datedJuly 2025.
6. **Security Bank:** cell-specific 2026 dates take precedence over the broad 2024 table heading. Gold/Wave cards are explicitly unavailable as published. PSBank Flexi monthly revolving/add-on and annual EIR are distinct. Loan service fees are not credit-card annual fees.
7. **RCBC:**Jul 1, 2026 revised deposit rates use TO column. Oct 30, 2026 card advisory changes installment processing/channel terms. Older hotline/web conversion instructions are not presented as current.
8. **Maybank:**undatedMP 1 page and datedFeb 2025 general rate sheet disagree; both evidence sets retained. Conditional up-to 3.25%grossp.a. is not a universal rate. Dec 5, 2026 transfer-limit announcements remain future as ofNov 29. Maybank is not Maya.
9. **Queenbank:**official rate/product images were visually transcribed and preserved; path year is not an effective date. Unlabelled rate periodicity remains unresolved.
10. **BPI / BDO / BankCom:**BPI includes monthly/yearly card fees and conditional deposit bonuses; BDO card tariff revisedSep 2026 uses monthly membership; BankCom has starred Platinum/World alternatives requiring current applicability confirmation. BPI PlanAhead tax-free marketing language was not promoted as a present tax-exemption claim.
11. **Producers:**27 completed Phase 3 records reused. Existing BSP/bank InstaPay and BDA-maintaining-balance conflicts remain open; no silent overwrite.

All 20 requested topics are assessed for every bank in Requirements Matrix. Missing product details, loan requirements, current rate/fee quotations, source effective dates, inaccessible pages and local availability are actionable gaps, not fabricated completions. Public sources may not disclose all eligibility, loan pricing or fees. The file is a research deliverable with limitations, not an import-ready certification of all present offers.

12. **Metrobank SSS Pensioner:** the official page prints the malformed rate `0.0.625%` and contains conflicting maintaining-balance wording. Original wording is retained, flagged and excluded from validated numeric claims. No correction was guessed.

## Identity preservation and duplicate review

New IDs beginPRD-0268 after the original/Phase 3 registry range; PRD-0201 remains reserved/excluded. Exact bank/name matches and documented aliases reuse existing IDs, including BPI #SaveUp/PersonalLoan/Rewards, Metrobank debit-savings/PersonalLoan/MFree, LANDBANKATMsavings, RCBCPersonalLoan, SecurityEasySavings/Wave, CBCATMsavings, BankComATMsavings/SalaryLoan/Classic and PNBVisaClassic. Product families, currency/client/tier variants and ambiguous originals remain separate evidence rather than fuzzy-merged.

## Validation and integrity

45 checks passed;0 failed. VALIDATION_RESULTS.json contains actual checks. Source-file SHA 256 comparisons, canonical scope/ownership, unique product IDs/keys,20×23 coverage, source/claim links, original-ID ownership, all 27 Producers IDs, major temporal/rate/fee exceptions, source-domain identity and workbook readability/CRC/formula-safety were validated.

INPUT_INTEGRITY_RESULTS.json compares the original E workbook, canonical master reference, Phase 3 workbook/report and Phase 3 registry against the pre-collection INPUT_BASELINE.json. All five files match exactly. Workbook was saved as a new Phase 4 file; no existing datasets were overwritten.

No Flask application or database client was loaded; no live database connection, SQL, record mutation, migration, schema change or dataset import was performed. Live database contents were **not independently queried** for this research, so no unsupported before/after record-count claim is made.


Independent final rebuild: all five semantic artifacts (catalog, claims, variants, 460-requirement matrix and ID registry) reproduced identical SHA256 hashes. See IDEMPOTENCY_RESULTS.json. FILE_INVENTORY.json lists all Phase4 artifacts with byte sizes and SHA256 checksums, excluding its own self-referential checksum.

## Review and next actions

Review P 1 rate/fee/date/identity exceptions first. Obtain bank responses or current official detailed disclosures for Missing Fields and indexed-only records; confirm Pangasinan branch product access separately. Resolve contradictory tariffs explicitly before any future import. No later collection/integration phase was started.

## Key official evidence

- [BPI deposit rate schedule](https://www.bpi.com.ph/personal/bank/deposits/deposit-rates-savings-and-checking) and [card rates/fees](https://www.bpi.com.ph/personal/cards/credit-cards/rates-and-fees).
- [Metrobank card fee disclosures](https://www.metrobank.com.ph/articles/credit-card-rates-and-fees); full tables recovered from the public HTML embedded JSON.
- [LANDBANK deposit information](https://www.landbank.com/storage/uploads/files/library/deposit-account-informationpdf/deposit-account-informationpdf-2025-10-02-7c53c01a.pdf).
- [RCBC fees](https://rcbccredit.com/card-fees-and-charges) and [Oct 30, 2026 change](https://rcbccredit.com/advisories/updates-to-your-credit-card-fees-100).
- [Security account summary](https://www.securitybank.com/personal/accounts/fees-charges/), [EastWest rates](https://www.eastwestbanker.com/help-and-support-center/deposit/interest-rates), [CitySavings time deposits](https://www.citysavings.com.ph/deposits/time-deposit), [Queenbank rates/images](https://www.queenbank.com.ph/rates_fees.html).

Full per-claim source URLs, page/table/image/JSONlocators, archival paths and hashes are in the workbook/source register.
