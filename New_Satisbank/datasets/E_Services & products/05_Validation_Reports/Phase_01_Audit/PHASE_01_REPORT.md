# Phase 01 - Services and products dataset audit (D012-D018)

Audit date: 2026-11-28 (Asia/Taipei). Primary workbook: datasets/E_Services & products.xlsx. Canonical bank reference: datasets_updated_2/original/B_Bank master & scope.xlsx, Bank Master. All 49 bank IDs are preserved. No database connection, SQL, import, application initialization, bank-data correction or source-workbook save occurred.

## Scope and backup

The original workbook was copied byte-for-byte to [E_Services & products_ORIGINAL_BACKUP.xlsx](../../06_Backup/Phase_01_Audit/E_Services%20%26%20products_ORIGINAL_BACKUP.xlsx). Its ZIP CRC and SHA-256 were checked; the original chart/format/formula package was not re-saved. The master reference was separately backed up. SOURCE_INTEGRITY_BASELINE.json and the Audit_Integrity tab record the original and backup hashes.

Primary SHA-256: 5fd29be9519c779d31864dbd6ad7bf08b00cb9b4146483a58ce777c34b21c347. All four available E copies have identical inspected worksheet data despite different binary packages; all three master copies agree on the canonical master. The current primary is byte-identical to the updated_2 copy. No folder was renamed or selected as a new import source.

All 21 worksheets, 2,160 nonempty data rows and 362 worksheet/field combinations were inspected. Historical/raw and supporting rows are retained in the audit record index but are not counted as additional current products/rates. Every canonical bank has exactly seven requirement assessments (343 rows).

## Current completeness: separate dimensions

Bank coverage means a bank has a row, including a placeholder row. Field completeness means substantive supplied values in the explicitly listed audit profile, excluding unknown/unmapped/undisclosed/non-atomic URL/category-name placeholders. It is not a currentness or truth score. Mapping requires an existing same-bank PRD ID, not merely an ID-shaped string. Fully verified labels are taken from the detailed rows; no bank-specific financial claim was independently reverified.

| Requirement / dataset | Rows | Banks / 49 | Bank coverage | Known cells / profile cells | Field completeness | Valid product mapping | Full verified label rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D012 / Service Availability | 49 | 49/49 | 100.00% | 347/735 | 47.21% | N/A | 0/49 (0.00%) |
| D013 / Loan Types | 49 | 49/49 | 100.00% | 133/980 | 13.57% | N/A | 0/49 (0.00%) |
| D013 / Loan Product Details | 69 | 22/49 | 44.90% | 138/1035 | 13.33% | N/A | 0/69 (0.00%) |
| D014 / Product Catalog | 47 | 18/49 | 36.73% | 449/846 | 53.07% | N/A | 0/47 (0.00%) |
| D015 / Interest Rates | 362 | 49/49 | 100.00% | 3426/4344 | 78.87% | 27/362 (7.46%) | 0/362 (0.00%) |
| D016 / Fees and Balances | 96 | 22/49 | 44.90% | 710/1344 | 52.83% | 32/96 (33.33%) | 0/96 (0.00%) |
| D017 / Source Provenance | 205 | 49/49 | 100.00% | 1862/2665 | 69.87% | 44/205 (21.46%) | 0/205 (0.00%) |
| D018 / Validation | 166 | 49/49 | 100.00% | 1391/1826 | 76.18% | N/A | 3/166 (1.81%) |

| Dataset | Rows with substantive product name | Banks with a substantive name / 49 | Named-content bank coverage |
| --- | --- | --- | --- |
| Loan Product Details | 0 | 0/49 | 0.00% |
| Product Catalog | 40 | 18/49 | 36.73% |
| Interest Rates | 334 | 23/49 | 46.94% |
| Fees and Balances | 89 | 22/49 | 44.90% |

Named content is a local specificity measure, not verification. Loan category placeholders do not count as specific loan products, and No published rates found does not count as a rate-bearing product.
D018's Verified labels describe validation-log closure only. They are not verified banking facts or an overall 1.8% system-completion score. The total offered product/rate-tier/fee universe is unknown, so exhaustive catalog completion is not computable from row counts; N/A is used rather than an invented denominator.

| Matrix | Known yes/no claims | Decision denominator | Decision completeness |
| --- | --- | --- | --- |
| Service Availability | 223 | 539 | 41.37% |
| Loan Types | 84 | 882 | 9.52% |

The Read_Me and Field_Completeness tabs document the exact field profiles and classification counts. Nonblank percentages are provided separately; placeholder-filled cells do not count as complete. Explicit numeric zero and negative/zero service claims are retained. N/A is not automatically assumed to mean a justified non-applicable product.

## Principal findings

- D012: bank-row coverage is complete, but many service decisions and local availability statements lack verified bank-specific evidence. The detailed rows contain no fully Verified service records. Government identity directories cannot substantiate individual service offerings.
- D013: the 69 detail rows cover 22 banks and are category-disclosure records; all specific loan-name placeholders and missing term/amount/eligibility/document/collateral/processing disclosures are itemized. Currency and an explicit loan-to-catalog product key are absent schema concepts, separately flagged without modifying the source schema. The remaining banks require an applicability/offer check, not an assumption that loans exist.
- D013 cross-sheet gap: 15 affirmative loan-category claims have no detail row; all are Commercial Loan in the current snapshot. Loan_Category_Coverage assesses all 882 bank/category pairs without assuming an offer for unknown cells.
- D014: the catalog contains 47 rows, with incomplete official names/descriptions, eligibility, application and financial details. Unique PRD identifiers alone do not establish genuine products or an exhaustive bank catalog.
- D015: unmapped products, incomplete rate basis/date/tier context and dated quotation windows prevent safe current comparisons. Annual, minimum and maximum numerical rates are audited independently; zero is retained. A historical date is not silently treated as an expired product.
- D016: published fee schedules are incomplete, frequency often says only As Disclosed, and maintaining-balance information is unresolved. None reported is not a confirmed zero maintaining balance. Ambiguous fee labels and ended promotional terms require exact current official disclosure.
- D017: legacy REC references do not automatically resolve to current RT/FEE/PRD/LN IDs; explicit ID links and same-bank ownership are checked. A source URL or medium-confidence/Partially Verified label is not proof of the referenced claim.
- D018: validation remains mostly manual-review work. The Loan ID dictionary entry points to Loan Types although that matrix has no Loan ID column; the actual IDs are in Loan Product Details. The nine dictionary rows do not constitute a complete column-level dictionary for 21 worksheets. Existing_Validation_Log retains all 166 original issues and proposed corrections as recorded assertions; they are not newly verified fixes.

### Recorded summary discrepancies

| Requirement | Claimed verified | Detailed fully Verified labels | Interpretation |
| --- | --- | --- | --- |
| D012 | 27 | 0 | Do not equate collected rows or partial status with verified content |
| D013 | 22 | 0 | Do not equate collected rows or partial status with verified content |
| D014 | 0 | 0 | Do not equate collected rows or partial status with verified content |
| D015 | 0 | 0 | Do not equate collected rows or partial status with verified content |
| D016 | 0 | 0 | Do not equate collected rows or partial status with verified content |
| D017 | 0 | 0 | Do not equate collected rows or partial status with verified content |
| D018 | 3 | 3 | Log closure labels only, not financial verification |

The D012/D013 completion claims count partial/collected evidence differently from the detailed full-verification labels. Existing missing counts in Completion also mix different concepts (undisclosed rates, blank fee schedules, missing sources), so they are not a single overall completeness denominator. Original summaries are preserved, not corrected in place.

### Duplicates, conflicts and dates

Exact full-row duplicate groups: 0; identical payload groups excluding generated IDs: 0. The two views can overlap and must not be summed as distinct duplicate records. Every affected sheet/row is in Duplicates. No row was deleted.
Potential similar-product/tier rate conflict groups: 4. Different dates, sources or rate bases may explain these; no current rate was guessed. Rate_Raw_Lineage compares all 362 current rate rows with candidate historical rows, and Service_Claim_Changes records changed/unknown service claims across source snapshots.
Dated-window findings: 91; old-context review findings: 132. These counts span focus and historical/supporting records, can repeat one row across date fields, and are not counts of confirmed expired products. Date_Review provides record references and original date text. The 365-day freshness threshold is an audit triage choice, not a source validity standard.

## Missing information for every bank

Bank_Gaps_49 provides one row per canonical bank. Bank_Requirements_343 provides D012-D018 for each bank, existing record references, missing fields, required collection targets, priorities and suggested sources. Missing_Field_Register includes exact current values, source worksheet/row, required-value descriptions and source candidates. A row number of zero denotes an absent bank-level record, not an invented workbook row.

All_Record_Audit preserves every inspected original row as literal JSON. Existing record identifiers and names are retained; requested values are collection specifications rather than fabricated rates, balances, products or availability. P0 identity blockers are collected before product facts; P1 covers missing core disclosures, mapping and provenance; P2 reconciliation/freshness; P3 historical/supporting work.

## Suggested official sources and verification boundaries

Start with the [BSP Verifier](https://www.bsp.gov.ph/SitePages/FinancialStability/BSPVerifier.aspx) for institution identity and [PDIC's official insured-bank reference](https://chs.pdic.gov.ph/hc/en-us/articles/47917909910937-List-of-Insured-Banks) for the insured-bank listing pointer. These official portals were checked during this audit. They do not verify the workbook's service, rate or fee claims.
The [BSP financial-products reference](https://www.bsp.gov.ph/Pages/InclusiveFinance/FinancialProductsServices.aspx) is a collection-navigation aid. Bank-specific product pages, loan key fact sheets, dated deposit rate sheets and tariff/terms PDFs must supply actual product conditions. Bank website candidates in the master are retained as unverified suggestions; bank ownership/current status and each exact page require confirmation before acceptance.
Source_Candidates lists all 49 banks and regulatory entry points. Existing record URLs are preserved in Source_Verification, not silently promoted to valid/current evidence. No new bank financial values were collected, and no live banking claims were independently certified.

## Prioritized collection and reconciliation plan

1. Resolve canonical identity/operating-status blockers and verify candidate site ownership through official references. Keep all inventory IDs until an approved identity decision.
2. Establish applicable services and named product/loan inventories for every bank; document verified non-offers rather than guess. Preserve nationwide digital versus physical/local availability.
3. Collect current dated rates, fees and all three minimum-balance concepts with currency, basis, tier/term, frequency, conditions and source quotes. Separate historical/promotional terms.
4. Map each actual product to a same-bank PRD ID. Link exact LN/PRD/RT/FEE records to source IDs, sections, evidence and dated reviewer decisions; reconcile legacy REC IDs explicitly.
5. Resolve duplicate/conflict candidates after provenance review and rerun validation. Update completion documentation only after collecting supported values. No changes or imports are authorized by this audit.

## Validation and integrity

25 artifact/count/reconciliation checks passed, zero failed. The output archive is valid/readable, has no executable source-formula cells, retains all original records, and contains all 343 bank-requirement rows and 13,410 detailed findings. Formula-like source text is stored as literal text; the audit percentages are numeric results with explicit denominators.
Eight focused primary-key checks found no blank, duplicate or malformed keys; 13 independent zero/placeholder/URL/date classification edge cases also passed. All seven original workbook files and both requested/reference backups retain their recorded SHA-256 checksums. No source workbook, dataset, application file or database record was edited. No database connection or SQL was used. The analysis is tied to the preserved snapshot and cannot prevent later user edits.
Supporting reproducibility files: audit_workbook.py, render_audit.py, SOURCE_INTEGRITY_BASELINE.json and AUDIT_VALIDATION.json. The original workbook is not replaced by the audit output.
