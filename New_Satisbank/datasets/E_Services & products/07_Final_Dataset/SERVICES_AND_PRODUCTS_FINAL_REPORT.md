# SatisBank Services and Products — Phase 8 final report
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

Field completeness and source verification are separate. New granular rows alter denominators; a lower completeness percentage can reflect more honestly uncollected details rather than data loss. Neither row coverage nor source publication proves a current offer. The expected universe of all products, tiers and fees is unknown, so missing products and completion are not invented.

Requirement-level aggregate percentages:
| Requirement | Phase 1 field completeness | Final field completeness | Final source-supported cell rate |
| --- | --- | --- | --- |
| D012 | 47.21% | 52.38% | 20.54% |
| D013 | 13.45% | 22.84% | 13.67% |
| D014 | 53.07% | 35.81% | 22.20% |
| D015 | 78.87% | 82.71% | 16.58% |
| D016 | 52.83% | 60.26% | 50.61% |
| D017 | 69.87% | 82.00% | 74.53% |
| D018 | 76.18% | 84.73% | 0.00% |

All final worksheet totals:
| Worksheet | Final data rows |
| --- | --- |
| Completion | 7 |
| Service Availability | 49 |
| Loan Types | 49 |
| Loan Product Details | 195 |
| Product Catalog | 545 |
| Interest Rates | 466 |
| Fees and Balances | 559 |
| Source Provenance | 1917 |
| Validation | 178 |
| Bank Coverage | 49 |
| Pangasinan LGU Matrix | 184 |
| Pangasinan LGU Summary | 48 |
| Newly Collected Raw Data | 16 |
| Historical Offers | 5 |
| Data Dictionary | 16 |
| Data Quality Summary | 24 |
| Change Log | 18302 |
| Raw Earlier Rates | 337 |
| Raw Earlier Services | 44 |
| Raw Updated Rates | 336 |
| Raw Updated Services | 43 |
| Bank Master | 49 |
| Integration Claims | 5458 |
| Record Mapping | 547 |
| Completion Comparison | 8 |

The original 21 worksheets remain in order. Necessary appended sheets are Bank Master, Integration Claims, Record Mapping and Completion Comparison. Existing names Fees and Balances and Validation implement the requested “Fees and Minimum Balances” and “Data Validation” concepts without breaking their original names. Original columns retain their prefix order; additional columns separate support, scope and lineage.

## Verified, unverified and historical row classifications
| Dataset | Status | Rows |
| --- | --- | --- |
| Service Availability | LEGACY_REFERENCE_UNRESOLVED | 17 |
| Service Availability | PARTIALLY_VERIFIED_PUBLISHED_OFFERINGS | 32 |
| Loan Types | LEGACY_REFERENCE_UNRESOLVED | 29 |
| Loan Types | PARTIALLY_VERIFIED_PUBLISHED_OFFERINGS | 20 |
| Loan Product Details | LEGACY_REFERENCE_UNRESOLVED | 69 |
| Loan Product Details | PARTIALLY_VERIFIED_PUBLISHED_IDENTITY | 126 |
| Product Catalog | LEGACY_REFERENCE_UNRESOLVED | 28 |
| Product Catalog | PARTIALLY_VERIFIED_PUBLISHED_IDENTITY | 517 |
| Interest Rates | LEGACY_NOT_PUBLICLY_DISCLOSED | 38 |
| Interest Rates | LEGACY_UNRESOLVED | 266 |
| Interest Rates | LEGACY_CONFLICTING | 58 |
| Interest Rates | VERIFIED_PUBLISHED_CLAIM | 93 |
| Interest Rates | HISTORICAL_NOT_CURRENT | 11 |
| Fees and Balances | LEGACY_UNRESOLVED | 96 |
| Fees and Balances | VERIFIED_PUBLISHED_CLAIM | 462 |
| Fees and Balances | HISTORICAL_NOT_CURRENT | 1 |
| Source Provenance | LEGACY_REFERENCE_UNRESOLVED | 205 |
| Source Provenance | VERIFIED | 1183 |
| Source Provenance | HISTORICAL | 12 |
| Source Provenance | IDENTITY_SUPPORTED | 517 |
| Validation | LEGACY_REFERENCE_UNRESOLVED | 166 |
| Validation | AUDIT_HOLD | 7 |
| Validation | CONFLICTING | 4 |
| Validation | PRIOR_REGISTER_REFERENCE | 1 |

A “partially verified identity” row verifies the named identity/publication context, not the entire row. Legacy original financial wording is reference-only with an explicit disposition. Source Provenance rows distinguish claim-level proofs, historical proofs, identity-only proofs and unsupported old citations. No row is approved for guaranteed current use.

Final claim dispositions:
| Final disposition | Occurrences |
| --- | --- |
| AUDIT_ONLY_CONFLICTING | 175 |
| AUDIT_ONLY_HISTORICAL | 12 |
| AUDIT_ONLY_NOT_APPLICABLE | 107 |
| AUDIT_ONLY_NOT_PUBLICLY_DISCLOSED | 1091 |
| AUDIT_ONLY_UNRESOLVED | 2841 |
| DUPLICATE_EXCLUDED | 30 |
| INTEGRATED_PUBLISHED_CLAIM | 1183 |
| INTEGRATED_SUPPORTED_HISTORY | 12 |
| UNRESOLVED_ATTRIBUTE_MAPPING | 7 |

The 1,183 approved claims represent many attributes, including names, requirements, terms and descriptions; they are not 1,183 financial products. Their source-backed rate subset has 93 rows and their fee/balance subset has 462 rows. Complete raw wording, currency, rate periods, financial basis, tiers, effective/expiration dates when explicit and eligibility conditions remain available in the approved CSV/raw payloads.

## Bank coverage, mappings and source verification
All 49 canonical bank IDs are retained. Supported product identities exist for 32 banks; approved claim evidence covers 33, including bank-level rail fees without invented product IDs. Catalog references cover 40 banks. Rates and fees can legitimately have no product mapping when the source is bank/rail/client-level or unresolved. BANK_COVERAGE_AND_GAPS.csv lists all 49 banks.

| Cohort | Phase 1 links | Final structural links | Final identity-supported links | What this proves |
| --- | --- | --- | --- | --- |
| Original 362 rates | 27/362 (7.46%) | 299/362 (82.60%) | 295/362 (81.49%) | Identity relationships only, not rate validity |
| Original 96 fees | 32/96 (33.33%) | 77/96 (80.21%) | 66/96 (68.75%) | Identity relationships only, not fee validity |
| All final 466 rates | Not comparable | 403/466 (86.48%) | 399/466 (85.62%) | Includes 104 new granular published/historical rows |
| All final 559 fee/balance rows | Not comparable | 431/559 (77.10%) | 420/559 (75.13%) | Bank/rail/client-scope rows legitimately have no product ID |

Source Provenance contains 1,917 rows, of which 1,712 carry integrated claim/identity support (89.31% traceable-row coverage): 1,183 approved claims, 12 historical claims and 517 identity proofs. The other 205 original citations remain unresolved references. There are 185 distinct source keys for approved claims; reused official documents can support multiple scoped records. The complete earlier registry has 910 source references, including failed/unverified sources; they are not all treated as verified. Dates and current validity remain separately assessed.

## Corrections and audit trail
There are 18,279 field transformations, including metadata additions; this is not a count of unique corrected banking facts. Detailed corrected-original-record counts and old/new values are in BEFORE_AFTER_COMPLETENESS_REPORT.md, Change Log and TRANSFORMATIONS.json. Original source workbook, historical/raw sheets and earlier phase files are preserved.

Canonical bank/product identities and approved mappings were standardized without changing bank IDs. Ambiguous aggregates (including combined product variants) were not forced into a single product. Monthly add-on, annual interest, APR/EIR, promotional increments, marginal tiers and whole-balance schedules remain distinguished. A missing amount is never zero. Regulatory authorization is never substituted for product availability, and national publication never establishes a Pangasinan branch offer.

Seven fee-attribute errors remain held:
| Claim ID | Reason |
| --- | --- |
| REC6-292F992329FD15F5 | Feed warehouse is a project/facility item, not a transaction fee. |
| REC6-0A8045F7C2FCB8DA | General loan purposes mention placement expenses, not a bank fee schedule. |
| REC6-1D312A18B6536B6F | Payment-channel description mentions biller/government fees, not a bank fee schedule. |
| REC6-69618BE1C8FAD2C1 | Borrower/industry eligibility list misclassified as a processing fee. |
| REC6-A0BE0E9ACAF826F2 | Permission to pre-terminate does not establish a fee or penalty. |
| REC6-45B41704E9508B64 | Permission to pre-terminate does not establish a fee or penalty. |
| REC6-E667167E27FFB83A | Permission to pre-terminate does not establish a fee or penalty. |

Four classification conflicts remain explicit: SB-002 Asia United Bank, SB-004 Bank of Commerce, SB-016 EastWest and SB-027 Philtrust; canonical Commercial Bank versus BSP Universal Bank. Canonical labels were retained. BSP public evidence is dated, and the later unavailable endpoint was not treated as confirmation of every institution's present operation.

The Phase 7 reassessment registers are preserved: 13,832 overlapping core findings, including structural mapping resolutions and retained conflicts, plus 2,202 supplemental gaps still lacking exact product-field proof. These are overlapping review cohorts, not a unique total of defects. Phase 8 does not auto-close old issues based on unrelated bank-level evidence.

## Validation and integrity
**128/128 automated checks passed; 0 failed.** Tests cover read-back, ZIP CRC, stable IDs, same-bank FKs, source archives and hashes, exact raw JSON, duplicate/hold segregation, missing/status handling, numeric/date/null semantics, CSV/Excel agreement, completeness recomputation and complete original-cell audit trails.

All 2,401 baseline inputs remain byte-identical. Original workbook and both preserved original backups retain SHA-256:
5fd29be9519c779d31864dbd6ad7bf08b00cb9b4146483a58ce777c34b21c347

Final workbook SHA-256:
886c869f0afa5a31115280b4386f323714c37164e48ce9bca476fc87a5b24243

No live database connection/import, schema migration, backend/frontend update or user-record operation occurred. Database/phase3/final_schema.sql remains unchanged. The output workbook is a separate file; the original was not overwritten.

Native Microsoft Excel successfully opened the workbook read-only, confirmed all 25 worksheet row counts, and closed without saving. Its before/after hashes match. OOXML/openpyxl checks also passed. A human visual inspection remains a review item; no screenshot-based visual approval is claimed.

## Database compatibility and reproducibility
| Staging table | Rows |
| --- | --- |
| sb_source_files | 222 |
| sb_dataset_registry | 1 |
| sb_import_batches | 1 |
| sb_source_evidence | 1943 |
| sb_stage_records | 1943 |
| sb_stage_bank_evidence | 49 |
| sb_stage_products | 517 |
| sb_stage_rates | 93 |
| sb_stage_fees | 462 |
| sb_stage_service_evidence | 194 |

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
