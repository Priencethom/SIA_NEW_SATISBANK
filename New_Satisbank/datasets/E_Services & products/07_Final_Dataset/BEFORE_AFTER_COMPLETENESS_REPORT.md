# Phase 8 before-and-after completeness report
As of 2026-11-29. Baseline: the original workbook and Phase 1 fixed field profiles. No live database access.

## Method
Field completeness counts substantive cells using the Phase 1 classifier and the same field lists. Blank, unknown, unverified, undisclosed and unmapped placeholders do not count. Machine-status placeholders are also excluded. Populated values are not automatically verified. Final source-supported cells require an explicit claim/identity reference in Field Evidence JSON; identity evidence supports the name/URL/publication context, never every product term. Historic evidence is identified separately and is not a current-offer certification.

Open product, tier and fee universes have no defensible expected total. Missing total products are therefore UNKNOWN, not zero. New granular rows change the field denominator; declines such as Product Catalog 53.07% to 35.81% reflect the larger and more honestly sparse catalog, not deletion of evidence. D013 combines Loan Types and Loan Product Details in the Completion sheet. D018 is a validation register: 0% source-supported financial-fact cells does not mean automated tests failed.

## Dataset comparison
| ID | Dataset | Before rows | Final rows | Added | Before populated fields | Final populated fields | Final source-supported fields |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D012 | Service Availability | 49 | 49 | 0 | 347/735 (47.21%) | 385/735 (52.38%) | 151/735 (20.54%) |
| D013 | Loan Types | 49 | 49 | 0 | 133/980 (13.57%) | 182/980 (18.57%) | 88/980 (8.98%) |
| D013 | Loan Product Details | 69 | 195 | 126 | 138/1035 (13.33%) | 710/2925 (24.27%) | 446/2925 (15.25%) |
| D014 | Product Catalog | 47 | 545 | 498 | 449/846 (53.07%) | 3513/9810 (35.81%) | 2178/9810 (22.20%) |
| D015 | Interest Rates | 362 | 466 | 104 | 3426/4344 (78.87%) | 4625/5592 (82.71%) | 927/5592 (16.58%) |
| D016 | Fees and Balances | 96 | 559 | 463 | 710/1344 (52.83%) | 4716/7826 (60.26%) | 3961/7826 (50.61%) |
| D017 | Source Provenance | 205 | 1917 | 1712 | 1862/2665 (69.87%) | 20436/24921 (82.00%) | 18574/24921 (74.53%) |
| D018 | Validation | 166 | 178 | 12 | 1391/1826 (76.18%) | 1659/1958 (84.73%) | 0/1958 (0.00%) |

## D012–D018 requirement aggregates
| Requirement | Phase 1 field completeness | Final field completeness | Final source-supported cell rate |
| --- | --- | --- | --- |
| D012 | 47.21% | 52.38% | 20.54% |
| D013 | 13.45% | 22.84% | 13.67% |
| D014 | 53.07% | 35.81% | 22.20% |
| D015 | 78.87% | 82.71% | 16.58% |
| D016 | 52.83% | 60.26% | 50.61% |
| D017 | 69.87% | 82.00% | 74.53% |
| D018 | 76.18% | 84.73% | 0.00% |

## Fixed original-cohort and final mapping comparison
| Cohort | Phase 1 links | Final structural links | Final identity-supported links | What this proves |
| --- | --- | --- | --- | --- |
| Original 362 rates | 27/362 (7.46%) | 299/362 (82.60%) | 295/362 (81.49%) | Identity relationships only, not rate validity |
| Original 96 fees | 32/96 (33.33%) | 77/96 (80.21%) | 66/96 (68.75%) | Identity relationships only, not fee validity |
| All final 466 rates | Not comparable | 403/466 (86.48%) | 399/466 (85.62%) | Includes 104 new granular published/historical rows |
| All final 559 fee/balance rows | Not comparable | 431/559 (77.10%) | 420/559 (75.13%) | Bank/rail/client-scope rows legitimately have no product ID |

Of the previously unmapped 335 rate records, 273 now have reliable identity mappings and 62 remain unresolved. Of 64 previously unmapped fee records, 47 now have mappings and 17 remain unresolved. One earlier ambiguous rate aggregate and two earlier ambiguous fee aggregates were withdrawn rather than forced. Financial values were not verified merely by matching a product ID.

## Bank coverage and verification
All 49 canonical banks remain in both bank-level matrices and Bank Master. Product Catalog has references for 40/49 banks, but only 32/49 (65.31%) have a supported product identity. Approved published claims cover 33/49 banks, including bank-level transfer-fee evidence without a named product. Published rate claims cover 20 banks; published fee claims cover 30. See BANK_COVERAGE_AND_GAPS.csv for every bank, including the 17 without a supported identity. Product Catalog row coverage must not be presented as bank-service completeness.

Phase 1 recorded zero independently verified financial rows. Final integration contains 93 supported published interest claims and 462 fee/balance claims (not wholly verified/current contracts), plus 11 historical rates and one historical fee. Source Provenance grew from 205 reference rows to 1,917: 1,183 approved claim proofs, 12 historical proofs, 517 identity-only proofs and 205 retained unresolved references. Thus 1,712/1,917 (89.31%) provenance rows have integrated claim/identity traceability; missing publication/effective dates and current validity remain separate gaps. This is distinct from the 74.53% source-supported profile-cell rate for D017.

## Corrections, resolutions and unresolved work
All 18,279 transformations are recorded in Change Log and the full JSON audit. Counts of corrected original records below exclude newly appended records and added metadata columns; one record can have multiple changed cells.

| Original worksheet | Original records corrected | Existing cells changed |
| --- | --- | --- |
| Bank Coverage | 49 | 174 |
| Completion | 7 | 68 |
| Fees and Balances | 96 | 193 |
| Interest Rates | 362 | 847 |
| Loan Product Details | 69 | 69 |
| Loan Types | 49 | 137 |
| Product Catalog | 47 | 191 |
| Service Availability | 49 | 200 |
| Validation | 166 | 166 |

The seven semantic fee errors are quarantined in Validation, Integration Claims and SEMANTIC_HOLDS.json. Thirty exact duplicate claim occurrences are flagged and excluded from approved claims. No evidence or raw occurrence was erased. Four canonical/BSP classification conflicts remain unresolved, with canonical labels preserved. Phase 7's 13,832 overlapping prior finding reassessments and 2,202 supplemental unresolved gaps are exported in full; those are overlapping cohorts, not unique remaining defects.

CSV counterpart: BEFORE_AFTER_COMPLETENESS.csv. Full row-status counts: DATASET_STATUS_COUNTS.csv. Field-level audit: review_csv/Integration_Claims.csv and review_csv/Source_Provenance.csv.
