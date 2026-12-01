# Stage 1 — Final Release Preparation Validation

Status: **53 PASS, 0 FAIL**, isolated native database only. Manifest `7f17a9b8d0018b473e1aac1f59343019a0fbe708df2539a1738501c509df4381`.

## Results and evidence
- `validation/FINAL_RELEASE_TEST_RESULTS.json`: individual final checks and actual test timestamp.
- `validation/RESTORE_PROOF.json`, `SELECTED_CHECKPOINT.json` and selected CHECKPOINT JSON: fresh encrypted checkpoint reference and exact 46-object restore proof. Encrypted bytes remain in the private backup directory, not this review package.
- `validation/ISOLATED_BEFORE_AFTER_COUNTS.json`: counts for all 40 tables and six views. These are rehearsed expectations; the current live operational rows are still zero.
- `validation/ISOLATED_FOREIGN_KEYS.json`: all 97 foreign keys, zero orphans.
- `validation/FINAL_LIVE_INTEGRITY.json`: unchanged live fingerprints and FK audit after tests.
- `validation/REHEARSAL_LEDGER_REFERENCE.json`: protected exact operation ledger marked ISOLATED_REHEARSAL. Its metadata cannot be used as live authorization or a live rollback ledger.
- `validation/OWNER_WORKBOOK_VALIDATION.json`: real owner/date, record-specific decisions, 197 conditional approvals, 167 holds/pending, original proposal history retained.
- `validation/NATIVE_EXCEL_RESULTS.json`: both workbooks opened read-only in installed Excel, no save/hash change.
- `validation/FINAL_FILE_PRESERVATION.json` and the two context receipts: 6,293 prior files unchanged; zero prior/application/dataset edits. The separate historical phase3 SQL file was only hashed in the original context, never read into a report or modified.

## Important assertion boundaries
Fresh checkpoint and all data-changing tests used the original DPAPI user context. Excel required the interactive execution context, and 66 previously restricted parser dependency files were hash-checked there. No filesystem ACL or permanent execution-policy setting was changed.

The live deployment entry was **not executed**. Its genuine approval/manifest gates and shared SQL path were validated while actual data mutation remained isolated. No claim of a completed live release or browser redesign is made. Application code is unchanged, so the existing 370-check Phase10A suite was retained rather than regenerated. Existing retrieval and financial exclusion checks were rerun against the curated rehearsal data.

The original proposed package and prior fixture-only 43-check results are retained, not rewritten into genuine approvals. Initial debugging failures (restricted Excel logon/PowerShell policy, product-body line-break selector and mixed integer/string JSON rate-map hashing) were corrected before final validation; no live record was changed by those attempts.

## Before and after
| Dataset | Current live | Proposed after approval |
|---|---:|---:|
| sb_operational_banks | 0 | 34 |
| sb_operational_profiles | 0 | 34 |
| sb_operational_products | 0 | 49 |
| sb_operational_services | 0 | 31 |
| sb_operational_rates | 0 | 5 |
| sb_operational_fees | 0 | 0 |
| sb_source_evidence | 1956 | 2109 |
| sb_source_files | 280 | 335 |

Other table counts are unchanged. Forty approved category decisions update typed links in each of sb_stage_products and sb_sp_product_versions (80 fields total), while original JSON/raw/staged financial values and 1,956 existing source-evidence records remain unchanged. Thirty-four canonical statuses and four approved classifications change only in the eventual approved release. Profiles preserve the original regulatory label separately. Medium mappings retain raw product subtypes and eligibility.

## Remaining limits
Nine formerly supported decisions and 158 original unsupported scopes remain excluded. Fees/balances have no operational release. Existing bank-operation evidence establishes scoped national activity, not current Pangasinan branch operation or product availability. The new BSP recheck returned 403; archived official evidence is retained. The five Tonik records cover one time-deposit product and do not establish comparable current savings prices across banks. Other unknown financial values remain unavailable. Source withdrawal or expiry must be respected even inside the owner-approved validity horizon.
