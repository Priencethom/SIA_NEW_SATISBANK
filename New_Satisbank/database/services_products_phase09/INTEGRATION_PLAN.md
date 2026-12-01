# Services and Products — Phase 9 integration plan
Date: 2026-11-29. Status: prepared and isolated-tested; live changes await user approval.

## Scope and authoritative inputs
Use the frozen Phase 8 workbook and its checksum-pinned database_ready package. The package has 1,943 staging records: 49 bank references, 517 product identities, 1,183 approved published claims and 194 bank/category service references. The 93 rate and 462 fee/balance rows are subsets of those 1,183 claims. Other claims preserve product names, eligibility, documents and loan details in JSON without losing unsupported schema concepts.

Do not bulk-import review_csv. Its unresolved, conflicting, legacy and duplicate records are evidence for review, not operational data. The 12 supported historical claims remain in their separate Phase 8 archive; original historical records already in the database remain untouched. This proposed current-publication staging batch does not promote archived history to current terms.

Phase 8 reconciles 1,190 previously supported claims to 1,183 accepted published claims plus seven semantic fee holds. Thirty duplicate occurrences are audit-only. All 49 bank IDs remain unchanged. Four canonical/BSP classification conflicts remain open; no bank is reclassified by this import.

## Existing database
Actual engine: 10.4.32-MariaDB. There are 37 base tables, 6 views, and all base tables use InnoDB. Existing models include canonical bank identities, 17 service categories, source/evidence governance, staging, operational records, public release views, users, preferences, saved banks and saved comparisons. The inspected loader database/phase4/scripts/importer.py is pinned to a different fixed manifest/readiness distribution and therefore must not be pointed at this new package.

The Phase 8 CSVs carry package-local numeric IDs. Direct bulk loading could collide with existing IDs and product uniqueness constraints. The new importer resolves source natural keys, uses database-generated surrogate IDs, remaps every relevant FK, and preserves the existing canonical records.

## Proposed migration — not applied live
1. sb_sp_import_runs: immutable package/payload identity and import/rollback state.
2. sb_sp_import_objects: insertion ownership and row hashes for safe rollback.
3. sb_sp_product_versions: source-supported publication versions keyed to the canonical product ID.

No existing table or release view is altered. No schema_migrations history, bank classification, user, saved record or preference is replaced. DDL is separate from data import because MariaDB DDL implicitly commits. A partial migration causes a refusal requiring review. An empty migration can be removed with the guarded Python rollback; nonempty audit history cannot be silently dropped.

## Product and service reconciliation
The rehearsal found **28 matching existing product IDs**. Their bank ownership was checked; names/rows were preserved, and new disclosures were stored as versions. Another **489 products** are new. Together all **517 publication versions** are retained. A bank mismatch causes failure and transaction rollback. Existing unresolved product identities are not silently upgraded by an identity match.

456 product/category mappings use existing controlled service IDs; 61 remain NULL for review. Basic-deposit categories are not assumed to be savings without explicit naming. Agricultural, payroll/pension, generic vehicle, payment and combined-product categories are not forced into an unrelated service. The proposed mapping is SERVICE_CATEGORY_MAPPING_PROPOSAL.csv. No new questionnaire choices are inserted.

## Transaction and duplicate handling
Validate all CSV hashes, source archive hashes, row counts, schema references and claim gates before writes. Acquire one advisory import lock. Within one InnoDB transaction, create the run, resolve source-file keys, register the dataset/batch, insert evidence and generic rows, create typed rows and product versions, record ownership hashes, mark batch/run success, then commit. On any error, roll back all data writes; AUTO_INCREMENT gaps may remain, but counters are never reset.

A repeated unchanged successful package verifies owned row hashes and returns ALREADY_IMPORTED. Conflicting registry records, cross-bank products, existing batches outside this run ledger or changed imported rows fail closed. A rolled-back package requires a new explicit review instead of silently reactivating.

Rollback verifies every owned row, deletes in reverse dependency order and preserves pre-existing rows and audit history. Any later dependent record or changed imported row blocks rollback atomically. No TRUNCATE, REPLACE, INSERT IGNORE, broad DELETE or disabled FK checking is used.

## Source verification and operational release
Publication support is **CORROBORATED** in the existing schema. Operational VERIFIED additionally requires a real reviewer, appropriate scope, bank/product linkage and explicit verification/validity dates. Missing metadata is not invented. No imported row is automatically written to sb_operational_*.

For future per-record release, collect current bank-operation proof, correct service/product scope, effective dates, source validity horizon and explicit review. Resolve relevant classification, value, promotion, currency, period and product conflicts first. Preserve conditional/range wording, distinguish monthly add-on/APR/EIR/annual values and keep percentage fees separate from currency amounts. Historical, unresolved and held values remain ineligible. Such operational promotion needs a separate concrete review; this proposal grants no automatic release.

## Six-module integration
| Module | Integration files | Read contract | Compatibility behavior |
| --- | --- | --- | --- |
| Dashboard | dashboard_data.py; modules.py; module_data.py | Released bank views and shared recommendation engine | Staging does not create rankings or customer-satisfaction values. Missing evidence remains unavailable. |
| Comparison | comparison_data.py; module_data.py; templates/2-comparison/ | Only sb_public_products/rates/fees/services; selected canonical banks and service IDs | Source-scoped financial terms appear only when released; unverified values stay out. Up to 200 displayed rows per kind; the engine uses keyset batches. |
| Analytics | analytics_data.py; analytics_sources.py; analytics_statistics.py | Separate verified survey/review/BSP research adapters | Product disclosures do not become satisfaction ratings or respondent data. Synthetic data remains explicitly separate. |
| Recommendations | recommendation_engine.py; recommendations_data.py; module_data.py | sb_public_* views plus scoped, dated evidence_valid/financial_matches checks | No CORROBORATED publication or held fee contributes to financial matching. Missing data is not zero. |
| Bank Profile | bank_profile_data.py; module_data.py; templates/5-bankInfo/ | Same release views and canonical directory; claim provenance | Verified fixture terms rendered in native integration tests; unreleased real terms produce unavailable messages. |
| Onboarding Questionnaire | onboarding.py; auth.py; templates/auth/survey.html | Existing 49 canonical bank IDs and 17 canonical service IDs | No questionnaire, saved-preference or taxonomy replacement. Mapping proposals use existing IDs and leave uncertain categories NULL. |

## Record counts
| Table | Baseline | New in dry run | Isolated after | Live after |
| --- | --- | --- | --- | --- |
| sb_source_files | 58 | 222 | 280 | 58 |
| sb_dataset_registry | 57 | 1 | 58 | 57 |
| sb_import_batches | 22 | 1 | 23 | 22 |
| sb_source_evidence | 13 | 1943 | 1956 | 13 |
| sb_stage_records | 3322 | 1943 | 5265 | 3322 |
| sb_stage_bank_evidence | 202 | 49 | 251 | 202 |
| sb_sp_product_versions | 0 | 517 | 517 | 0 |
| sb_stage_products | 116 | 489 | 605 | 116 |
| sb_stage_rates | 362 | 93 | 455 | 362 |
| sb_stage_fees | 96 | 462 | 558 | 96 |
| sb_stage_service_evidence | 1421 | 194 | 1615 | 1421 |
| sb_sp_import_runs | 0 | 1 | 1 | 0 |
| sb_sp_import_objects | 0 | 5914 | 5914 | 0 |

All six public-view result sets remain unchanged in the real-data staging rehearsal. The positive UI tests use plainly labelled fictional terms only in disposable databases; those values are not collected bank information.

## Backup, preflight and deployment sequence
A fresh full protected backup was created and round-trip verified, then restored with exact schema/data fingerprints in isolated databases. Backup: .local-backups/services_products_phase09/pre_integration.dpapi. It contains private records only inside Windows CurrentUser DPAPI and is excluded from review artifacts.

After user approval, capture a new protected deployment checkpoint with common.py --refresh if the baseline is stale or any legitimate records have been added. Preserve all previous checkpoints. Fill the approval artifact with the real user decision/reference and exact current package, code, migration, baseline and backup hashes. The live guard refuses missing/mismatched approval, stale backups, changed original records/schemas and unexpected objects. This preserves legitimate additions by requiring a fresh baseline rather than deleting them.

Run migration separately, verify it, then run the transactional staging import. Compare protected fingerprints and every expected count. Only after those checks should future release-review work be considered. No deployment command has been executed against the live database.
