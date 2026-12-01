# Phase 10 — Final Services and Products Dataset Audit
Audit date: 2026-11-29 (Asia/Taipei). **Audit/preparation complete. No operational release authorized or executed.**

## Baseline and integrity
The live MariaDB database matched the accepted Phase 9 deployment before investigation and after validation: 40 base tables and six views. No live DML, DDL, operational-table/public-view change, data reimport, application change or threshold change occurred. Eight users, two preferences, two saved banks, one saved comparison, 49 bank identities and 17 service categories retain identical record fingerprints. Every operational table and public view remains empty.

All 4,972 pinned pre-existing application, dataset, Phase 9 audit and protected recovery files retain their hashes. Existing protected Phase 9 checkpoints were preserved rather than replaced. The existing test suite restored its protected pre-import snapshot in random isolated databases; the fresh Phase 10 fingerprint represents the actual live post-import state. See validation/integrity_baseline.json, baseline_reconciliation.json and FINAL_INTEGRITY.json. No personal account rows or decrypted backups were exported.

## Record reconciliation
| Dataset | Total audited | Legacy retained | Phase 9 projection |
| --- | --- | --- | --- |
| Products | 605 | 116 | 489 |
| Publication versions | 517 | 0 | 517 |
| Rates | 455 | 362 | 93 |
| Fees/balances | 558 | 96 | 462 |
| Service evidence | 1615 | 1421 | 194 |
| Bank evidence | 251 | 202 | 49 |
| Source evidence | 1956 | 13 | 1943 |

All **5,957 requested projection rows** have record-level audits. These projections overlap: they are not independent financial claims. Phase 9 owns 1,943 generic staging rows and 5,914 ledger entries. The 517 versions contain 28 reused IDs and 489 newly added product identities.

Of 605 product rows, 536 have named product IDs and 69 are category-level loan references with NULL product IDs. The 69 are rejected as operational product candidates without deleting the disclosures. Of 536 named IDs, 517 have new publication versions and 19 are legacy-only. Nine unapproved Phase 8 reference IDs are absent from live staging: PRD-0049, PRD-0093, PRD-0113, PRD-0128, PRD-0259, PRD-0260, PRD-0261, PRD-0262 and PRD-0416. No missing reference was invented/imported.

## All 61 category decisions
PRODUCT_CATEGORY_MAPPING_REVIEW.xlsx contains bank/product IDs, exact names, existing publication and canonical categories separately, proposals, official evidence, qualitative confidence, pending review status and rationale.

There are **40 supported existing-category proposals and 21 unresolved cases**. The 40 comprise 22 Personal Loans groupings, five Business Loans, four Savings, eight Other Services and one Remittance. Preserve named consumer/payroll/pension/business/payment subtypes; broad grouping does not imply identical eligibility or pricing. Medium-confidence umbrella groupings require explicit review.

Agricultural loans without a supported parent, motorcycles, mixed car/truck or personal/business families, jewelry/deposit-secured credit, unspecified basic deposits, menu/contact-only references and ambiguous UD Cash Loans remain unresolved. No category is created and no live mapping is changed.

Actual publication category mapping remains **456/517 (88.20%)**. Approval and later application of all 40 proposals would yield **496/517 (95.94%)**, leaving 21 unresolved. This is a conditional proposal rate, not an achieved live improvement. Older canonical categories are not silently substituted for missing version categories.

Legacy identity-link proposals cover **295/362 original rates (81.49%)**: 270 new links, 22 supported retained links, three proposed corrections, and 67 without a supported proposal. Fee identity proposals cover **66/96 (68.75%)**: 46 new links, 20 supported retained links and 30 without a supported proposal. Some older existing links lack adequate independent identity support and remain blocked raw data. None of these proposals verifies a financial amount or authorizes overwriting legacy rows.

## Four classification conflicts
| Bank | Canonical name | Retained class | Proposed class | BSP institution ID |
| --- | --- | --- | --- | --- |
| SB-002 | Asia United Bank | Commercial Bank | Universal Bank | 187845 |
| SB-004 | Bank of Commerce | Commercial Bank | Universal Bank | 187878 |
| SB-016 | EastWest Bank | Commercial Bank | Universal Bank | 187976 |
| SB-027 | Philtrust Bank | Commercial Bank | Universal Bank | 188122 |

All four current BSP records use **InstitutionTypeID2=2**, joined to the Financial Institution dictionary label **Universal Banks (UBs)**. The combined group and other subtype fields are not interchangeable. Same regulator identities corroborate stale Commercial Bank labels, rather than a canonical bank-ID mismatch. Corrections remain pending approval.

[Current BSP institutions](https://www.bsp.gov.ph/_api/web/lists/getbytitle('Institutions')/items?$select=Id,Title,InstitutionTypeID,InstitutionTypeID2,InstitutionTypeID3,Address,Website,Modified&$top=5000) and the [classification dictionary](https://www.bsp.gov.ph/_api/web/lists/getbytitle('Financial%20Institution')/items?%24select=Title%2CCode&%24top=5000) are archived as JSON with UTC capture times and SHA256. The classification workbook also contains historical BSP/bank disclosures. Bank of Commerce's source distinguishes universal operations on 2022-11-02 from circular publication; EastWest's source documents its 2012 change. AUB year-level 2012/2013 evidence is not assigned an invented exact upgrade day. Regulator maintenance timestamps are not license effective dates or operating-status approval.

## Product, rate and fee verification
314 official URLs were attempted: 266 parseable, 19 HTTP 403, six HTTP 404, 13 network/parse failures, nine HTTP-200 insufficient-text responses and one scanned/unextractable PDF. Raw source bytes and extracted text remain archived where accessible. Reachability or an unchanged archive never alone proves a current offer.

Fifty-four product fact packages across 18 banks have current identity/name, category grouping, customer eligibility and applicant-document evidence sufficient for human review. This does not approve their operating-bank parents, operational validity or Pangasinan availability. CBS employer accreditation documents are explicitly excluded as proof of individual employee-borrower documentation.

Of 455 rates, 48 bounded current-source claims were reconfirmed. Of 78 stored effective dates, **five** have explicit scoped effective-date semantics: Tonik SB-047 / PRD-0036, effective 2026-08-24, six months at 4% annual and 9/12/18/24 months at 3.5% annual. Separate tenors/conditions remain intact. [Official Tonik schedule](https://tonikbank.com/deposit-interest-rates/). These are five human-review fact packages, not current operational approvals.

Of 558 fee/balance records, 250 scoped source claims were reconfirmed. All 25 stored dates are retained, but **zero** have sufficiently reconfirmed effective-date semantics under this rule. Zero fee packages meet the complete dated review standard. Source publication/as-of/access dates are never substituted for effective dates. Genuine numeric zeros remain zero, missing values remain NULL, percentage fees remain percentages, and annual/monthly/add-on/EIR/APR, currency, client, tier, tenure, channel and promotional scope remain separate.

All 1,943 imported source-evidence rows have matching source-file hashes. Thirteen legacy evidence rows point to the missing file validation/verification_logs/official_evidence.json (source_file_id 58); no missing content was invented or silently repaired. Native statuses remain 10 UNVERIFIED and 1,946 CORROBORATED, **zero VERIFIED**. Hash validity measures custody, not substantive financial verification.

## Duplicates, history and rejected claims
No additional exact scoped numeric financial repetition/conflict was found when attribute/field/fee type, bank/product-or-original-name, currency, period/basis, tier, conditions/channel, frequency and dates are all respected. This narrow check does not clear **58 previously conflicting legacy rate rows**.

The separate PRODUCT_AND_SERVICE_REPETITION_REVIEW.csv identifies PRD-0028 and PRD-0030 under SB-027 sharing the placeholder “Unnamed/Unspecified Product”; preserve both IDs pending evidence. It also records 105 repeated bank/service evidence keys covering 212 source assertions. These may represent different sources/times, not duplicate contracts; review before operational consolidation.

All seven semantic fee holds remain excluded: facility/project descriptions, general loan purposes, third-party charges, eligibility lists and permission to pre-terminate do not establish bank fees. Duplicate claim occurrences and the 12 supported historical claims remain outside this current-publication batch with original archives preserved. Unverified legacy “not publicly disclosed” labels remain prior collection dispositions, not proof that no public disclosure exists.

## Candidates and operational counts
| Candidate state | Rows |
| --- | --- |
| Requires Additional Evidence | 3141 |
| Ready for Review | 59 |
| Rejected | 69 |
| Conflicting Information | 62 |
| Historical | 0 |
| Expired | 0 |
| Not Publicly Disclosed | 0 |
| Not Applicable | 0 |

| Entity | Candidates | Ready for human fact review | Insert eligible now | Eligible complete graph after approval of existing complete packages |
| --- | --- | --- | --- | --- |
| BANK | 49 | 0 | 0 | 0 |
| PROFILE | 49 | 0 | 0 | 0 |
| PRODUCT | 605 | 54 | 0 | 0 |
| SERVICE | 1615 | 0 | 0 | 0 |
| RATE | 455 | 5 | 0 | 0 |
| FEE | 558 | 0 | 0 | 0 |

The **59 Ready for Review packages are 54 products and five rates**. Reviewer Identity, Reviewer Approval, Verified On and Valid Until remain NULL on all actual candidates. No operating-bank package has a complete approved current-operation/reviewer/validity chain. Therefore approval of currently complete fact packages alone still yields **zero complete operational graphs**; leaf counts are not a deployment prediction.

Historical, Expired, Not Publicly Disclosed and Not Applicable are permitted states but have zero actual assignments without adequate evidence. Fictional isolated fixtures exercise exclusion rules. All actual financial operational validity and recommendation eligibility remain false.

## Completeness: fixed Phase 8 profiles
| Requirement | Populated / fixed cells | Phase 8 | Phase 9 | Phase 10 |
| --- | --- | --- | --- | --- |
| D012 | 385 / 735 | 52.38% | 52.38% | 52.38% |
| D013 | 892 / 3,905 | 22.84% | 22.84% | 22.84% |
| D014 | 3,513 / 9,810 | 35.81% | 35.81% | 35.81% |
| D015 | 4,625 / 5,592 | 82.71% | 82.71% | 82.71% |
| D016 | 4,716 / 7,826 | 60.26% | 60.26% | 60.26% |
| D017 | 20,436 / 24,921 | 82.00% | 82.00% | 82.00% |
| D018 | 1,659 / 1,958 | 84.73% | 84.73% | 84.73% |

These are substantive field-population measurements using unchanged Phase 8 denominators carried through Phase 9 and reapplied to the unchanged live snapshot. New research was not written into the original workbook to inflate percentages. D013 aggregates Loan Types and Loan Details; D018 measures populated validation cells, not verified financial facts. Source-supported cells are separate in the completeness workbook.

| Requirement / cohort | Rows | Banks with a row / 49 | Coverage |
| --- | --- | --- | --- |
| D012 / Service Evidence | 1615 | 49 | 100.00% |
| D013 / Named Loan Versions and Category References | 195 | 32 | 65.31% |
| D014 / Staged Products | 605 | 33 | 67.35% |
| D014 / Named Product IDs | 536 | 32 | 65.31% |
| D014 / Supported Publication Versions | 517 | 32 | 65.31% |
| D015 / Staged Rates | 455 | 49 | 100.00% |
| D016 / Staged Fee-Balance Records | 558 | 33 | 67.35% |
| D017 / Source Evidence | 1956 | 49 | 100.00% |

Row presence is not verified availability. Structural product links are 120/455 rates (26.37%) and 385/558 fees (69.00%). Excluding 109 genuinely product-inapplicable bank/rail/client/channel fee rows gives 385/449 applicable-or-unresolved fee links (85.75%).

Original-cohort Phase 8 cleaned structural links were 299/362 rates and 77/96 fees; these proposals were not applied to immutable legacy rows during Phase 9, so actual legacy mappings remain 27/362 and 32/96. Supported proposals, structural links and financial verification are different measures.

Operational source verification is **0/1,956**, current operational financial validity **0/455 rates and 0/558 fees**, and release readiness **0/3,331 candidates**. Audit coverage is **5,957/5,957 (100%)**, not financial completeness.

## Module readiness
| Module | Readiness | Remaining limitation |
| --- | --- | --- |
| Dashboard | 0 new operational records | No current-operation release parent; preserve unavailable-data messages. |
| Comparison | 0 new eligible financial comparisons | No complete approved graph; retain currency/tier/basis/channel distinctions. |
| Analytics | 0 new operational financial aggregates | This audit supplies no customer satisfaction, trust or loyalty measurements. |
| Recommendations | 0 new eligible financial inputs | Stage data stays excluded; five reviewable rates are from one bank, insufficient for comparative normalization. |
| Bank Profile | 54 product fact packages / 18 banks need review; 0 released | Operating parents, actual review metadata, validity horizons and local applicability remain missing. |
| Onboarding Questionnaire | 49 existing banks / 17 categories preserved | No inferred answers, taxonomy, preferences, weights or threshold changes. |

Product publication research supplies no customer-satisfaction observations, synthetic ratings, verified branch coordinates or confirmed Pangasinan branch offers.

## Validation and review
All **72 existing integration tests and 179 Phase 10 checks passed**; all 97 native FK relationships have zero orphans. All six workbooks opened read-only in installed Microsoft Excel and were not saved. CSV/JSON/Excel counts, values, formula safety, styles and required fields reconcile.

Read OPERATIONAL_VERIFICATION_REPORT.md, PHASE_10_VALIDATION_REPORT.md and PHASE_11_PROPOSED_RELEASE_PLAN.md. All requested outputs are in this directory; raw/cleaned/evidence/validation contain traceable supporting records.

**Phase 10 stops here. No Phase 11 deployment, operational write or application change has started. Await explicit user review and approval.**
