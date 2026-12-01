# Phase 07 — Services and Products Verification and Validation

Review date: **29 November 2026, Asia/Taipei**.

Phase7 review and artifact validation are complete. The combined dataset is **not fully verified or approved for operational import**. Supported published claims, unresolved evidence, unavailable services, historical records and financial conflicts remain separately identified. Original monetary values and prior files were preserved.

## Deliverables and scope

- [PHASE_07_VALIDATION.xlsx](PHASE_07_VALIDATION.xlsx)
- [Validation CSV/JSON tables](../../03_Cleaned_Data/Phase_07_Validation/)
- [Actual validation results](VALIDATION_RESULTS.json)
- [Before-and-after input integrity](INPUT_INTEGRITY_RESULTS.json)
- [File inventory](FILE_INVENTORY.csv)

The review covers **49 canonical banks, 716 product identities/references, 5,458 combined claim rows, 2,496 service-evidence rows and 910 prior source entries**. The product total includes retained legacy references; it is not a count of fully verified active products.

All **13,832 consolidated prior finding/group entries**, plus **2,202 additional earlier per-field/bank-requirement entries**, received a recorded reassessment. Cohorts overlap and must not be interpreted as that many unique missing banking facts.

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
| NOT_PUBLICLY_DISCLOSED | 1,091 |
| UNRESOLVED | 2,841 |
| CONFLICTING | 175 |
| NOT_APPLICABLE | 107 |
| HISTORICAL | 24 |
| VERIFIED | 1,190 |

**1,932 unique claims previously labelled VERIFIED** were downgraded or qualified after the stricter evidence/semantic checks. This does not establish that every statement is false: some need manual visual alignment, a more precise locator, original-term clarification, supported identity or a disclosed rate period. Both original and revised states are retained in Claims_Reviewed and Status_Changes.

UNRESOLVED is not “unavailable.” NOT_PUBLICLY_DISCLOSED is not zero. NOT_APPLICABLE is not a guessed non-offer. Temporary/unlaunched service conditions are recorded separately in Service_Review.

## Bank identities and classifications

The preserved official public BSP institution response contains explicit institution IDs, titles and classification codes for all49 canonical identities. The archive was captured on **27 November2026**, with directory-record maintenance metadata dated23November2026. These dates are not license-issuance or product-effective dates.

Fresh public GETs of the BSP institution and classification-code endpoints returned **403**. The report therefore distinguishes the preserved official evidence from live re-verification. Directory membership alone does not establish current operation or service availability.

| Bank ID | Canonical classification | Archived official BSP classification | Disposition |
|---|---|---|---|
| SB-002 | Commercial Bank | Universal Bank | Conflict retained; master unchanged |
| SB-004 | Commercial Bank | Universal Bank | Conflict retained; master unchanged |
| SB-016 | Commercial Bank | Universal Bank | Conflict retained; master unchanged |
| SB-027 | Commercial Bank | Universal Bank | Conflict retained; master unchanged |

The four discrepancies concern Asia United Bank, Bank of Commerce, EastWest Bank and Philtrust Bank. Bank_Identity_Class retains both values, official institution IDs and source references. No reclassification or master update was applied.

The preserved public BSP response is [available locally](../../../database/phase9/phase9a/evidence/bsp_institutions_public.json). No bank operation, branch, product or fee claim is verified merely from this identity evidence.

## Outstanding-issue reinvestigation

| Cohort | Entries reassessed |
|---|---:|
| PHASE2_TO6_PRIOR_REGISTER | 246 |
| PHASE1_FINDINGS | 13,410 |
| UNMAPPED_PRODUCT_RECORDS | 160 |
| PHASE6_CONFLICT_GROUPS | 11 |
| PRODUCT_DUPLICATE_GROUP | 1 |
| PHASE1_RATE_CONFLICT_GROUPS | 4 |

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

**48 fresh public GET attempts** cover46 issue-linked URLs and the two BSP endpoints. Response status distribution: {'403': 2, '200': 35, '500': 1, '404': 10}. Every attempt, redirect, response bytes/hash or failure is retained in the Phase7 source manifest.

The910 prior source entries additionally received syntax, recognized-authority, archive-hash and claim-locator review. A row explicitly says whether its check is archived-evidence review or a fresh public GET; no blanket claim that every URL was freshly reachable is made.

HTTP200 shells and loading/error bodies do not verify terms.404/403/timeouts do not establish that a bank lacks the service. Some financial values remain unresolved because official sources themselves conflict or omit effective dates/customer scope.

## Updated completeness: D012–D018

The original Phase1 field profiles and substantive-cell classifier were replayed exactly against the original workbook. Normalized unknown enum codes are treated as unknown. Presence and supported-field completeness are separate.

**Presence** = substantive cells / explicit profile cells. **Supported fields** additionally satisfy the relevant Phase7 support criteria. They are not overall bank truth scores. Source metadata, confirmed review dates and structural fields have their own scopes.

| Requirement / dataset | Phase1 field presence | Phase7 field presence | Phase7 supported fields | Phase7 cells: substantive / denominator | Row universe: Phase1 → Phase7 |
|---|---:|---:|---:|---:|---:|
| D012 / Service Availability | 47.21% | 52.93% | 23.40% | 389/735 | 49 → 49 |
| D013 / Loan Product Details | 13.33% | 35.70% | 20.67% | 1,178/3,300 | 69 → 220 |
| D013 / Loan Types | 13.57% | 21.43% | 15.92% | 210/980 | 49 → 49 |
| D014 / Product Catalog | 53.07% | 44.59% | 25.49% | 5,747/12,888 | 47 → 716 |
| D015 / Interest Rates | 78.87% | 70.45% | 6.93% | 8,843/12,552 | 362 → 1046 |
| D016 / Fees and Balances | 52.83% | 56.36% | 13.59% | 16,554/29,372 | 96 → 2098 |
| D017 / Source Provenance | 69.87% | 65.84% | 17.20% | 46,460/70,564 | 205 → 5428 |
| D018 / Validation | 76.18% | 66.50% | 0.78% | 3,087/4,642 | 166 → 422 |

The new product, loan, financial-fact and record-to-source universes are more granular and larger. Their percentage changes are not like-for-like estimates of total offered-product completion. The two49-bank decision matrices retain fixed bank/profile denominators. No complete universe of offered products, rate tiers or fees is known, so no exhaustive-catalog percentage is invented.

D018 measures the field completeness of the consolidated422 validation-log/group entries. The13,410 detailed Phase1 cell findings are separately reassessed rather than duplicated into that log denominator. A reviewed unresolved disposition is not a closed financial issue; supported closure fields are intentionally sparse. Artifact test pass rate and issue-review coverage are separate from D018 data completeness.

### Fixed original-cohort mapping comparison

| Dataset | Fixed denominator | Phase1 structural links | Phase7 structural links | Phase7 identity-supported links |
|---|---:|---:|---:|---:|
| Interest Rates | 362 | 27 (7.46%) | 299 (82.60%) | 295 (81.49%) |
| Fees and Balances | 96 | 32 (33.33%) | 77 (80.21%) | 66 (68.75%) |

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

**46/46 checks passed.** Actual results are included in [JSON](VALIDATION_RESULTS.json), [CSV](VALIDATION_RESULTS.csv) and the workbook.

Checks cover original-value preservation, every prior issue cohort, canonical and product keys, same-bank ownership, verified-evidence gates, number/period boundaries, historical status, exact Phase1 baseline replay, completeness arithmetic, original mapping denominators, isolated relational tests, every CSV/Excel value, UTF-8 encoding, literal text/no formulas, and XLSX ZIP integrity. Numerical comparison allows only Excel floating-point representation tolerance; original monetary values were not revised.

All **2181 protected input files** retain their pre-review hashes, including the original workbook, Phase1–6 evidence/outputs, canonical reference, saved schema and selected public identity-reference files.

## Organization and remaining work

The Phase7 folders under01_Official_Sources and02_Raw_Extracted_Data retain public source attempts and evidence.03_Cleaned_Data contains all validation CSV/JSON tables;04_Verified_Data contains the supported-published-claim view.05_Validation_Reports contains this workbook/report, scripts, tests, metrics, integrity and inventory.

Evidence shortfalls, matrix alignment, undisclosed dates, source contradictions, missing catalog coverage and unforced mappings remain explicit follow-up work. The data must not be described as fully verified or directly import-ready. No application files, original datasets or live records were changed. No following phase was started.

To reproduce from retained evidence, run build_phase07.py, validate_phase07.py and finalize_phase07.py from this folder using Python -B. Source collection is separate and is not repeated by those commands.
