# SatisBank Services and Products — Phase 9 integration report
Date: 2026-11-29  
Status: **PLAN, MIGRATION AND IMPORT PREPARATION COMPLETE; LIVE DEPLOYMENT AWAITS APPROVAL**

## Work completed
Inspected the actual MariaDB schema and data counts, existing Flask connection/routing, Phase 4 import tools, module_data retrieval services, recommendation evidence gates, six module adapters, onboarding catalogs and Phase 8 package manifests. Prepared and native-engine tested a transaction-safe loader, a three-table audit/version migration, product reconciliation, controlled-service mapping and guarded rollback.

No existing application source was edited. No live database migration/import/release or user-record update occurred. The live server was started by the user through XAMPP; final original database fingerprints exactly match the fresh captured baseline.

## Backup and baseline
Engine: 10.4.32-MariaDB; 37 InnoDB tables and 6 views. The protected backup was verified in memory and restored with exact fingerprints in every isolated test environment.
| Preserved table | Records before/after | Integrity |
| --- | --- | --- |
| users | 8 | Exact data/schema hash match |
| user_preferences | 2 | Exact data/schema hash match |
| sb_saved_banks | 2 | Exact data/schema hash match |
| sb_saved_comparisons | 1 | Exact data/schema hash match |
| sb_bank_identities | 49 | Exact data/schema hash match |
| sb_service_categories | 17 | Exact data/schema hash match |

The encrypted backup is .local-backups/services_products_phase09/pre_integration.dpapi; SHA-256 30b25feb01bdc85a6012fc3aed456513c23e1ba6cbc4d6cc082418eb123d8e51. Only sanitized metadata is in this directory. All pre-existing file hashes in validation/file_baseline.json remain unchanged.

## Input reconciliation and exclusions
Phase 8 has 545 catalog rows, 466 rate rows and 559 fee/balance rows including unresolved legacy references and supported history. Those worksheet totals are not live-import approval counts.

The proposed package imports **1,943 staging rows**, including **1,183 accepted published claims**, **517 supported product identities**, 49 bank references and 194 service-category references. Seven incorrectly extracted fee claims, 30 duplicate occurrences and other unverified/conflicting/undisclosed claims are excluded from this approved-publication import. The 12 supported historical claims remain separately archived; no historical value is promoted to a current offer. Existing raw/historical/database records remain preserved.

Source proof stays CORROBORATED, not operational VERIFIED. No source reviewer, current status, financial amount or validity date is invented.

## Proposed migration and native dry-run results
The proposed tables are sb_sp_import_runs, sb_sp_import_objects and sb_sp_product_versions. Existing live schemas and views remain unchanged. No migration was applied live.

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

Twenty-eight existing product IDs were reused without overwriting names, bank ownership or source records. Four hundred eighty-nine new canonical staging product rows and all 517 disclosure-version rows were inserted in the isolated database. See EXISTING_PRODUCT_RECONCILIATION.csv.

All source/batch/evidence/stage surrogate IDs were remapped; package-local IDs were never bulk-loaded as live IDs. Final service mappings: 456 mapped to existing categories, 61 left unresolved without forcing. All 17 existing service choices and 49 bank choices remain intact.

## Functional integration and missing information
| Module | Integration files | Read contract | Compatibility behavior |
| --- | --- | --- | --- |
| Dashboard | dashboard_data.py; modules.py; module_data.py | Released bank views and shared recommendation engine | Staging does not create rankings or customer-satisfaction values. Missing evidence remains unavailable. |
| Comparison | comparison_data.py; module_data.py; templates/2-comparison/ | Only sb_public_products/rates/fees/services; selected canonical banks and service IDs | Source-scoped financial terms appear only when released; unverified values stay out. Up to 200 displayed rows per kind; the engine uses keyset batches. |
| Analytics | analytics_data.py; analytics_sources.py; analytics_statistics.py | Separate verified survey/review/BSP research adapters | Product disclosures do not become satisfaction ratings or respondent data. Synthetic data remains explicitly separate. |
| Recommendations | recommendation_engine.py; recommendations_data.py; module_data.py | sb_public_* views plus scoped, dated evidence_valid/financial_matches checks | No CORROBORATED publication or held fee contributes to financial matching. Missing data is not zero. |
| Bank Profile | bank_profile_data.py; module_data.py; templates/5-bankInfo/ | Same release views and canonical directory; claim provenance | Verified fixture terms rendered in native integration tests; unreleased real terms produce unavailable messages. |
| Onboarding Questionnaire | onboarding.py; auth.py; templates/auth/survey.html | Existing 49 canonical bank IDs and 17 canonical service IDs | No questionnaire, saved-preference or taxonomy replacement. Mapping proposals use existing IDs and leave uncertain categories NULL. |

Actual released financial records remain unchanged because the new publication proofs are not operationally approved. This is a material limitation: **approving the staging import will not by itself make new financial values appear in the six modules**. Current operational facts require per-record verification and release. Existing unavailable/pending-verification messages continue to display. No unverified financial value contributes to personalized recommendations.

Isolated positive fixtures demonstrated that eligible verified rates/fees render in Comparison and Bank Profile and reach comparable financial matching. Explicit zero fees remain zero. CORROBORATED, expired, missing-effective-date, missing-currency and monthly-period values were excluded from annual financial matching. Fictional fixture values are not real bank research and were never inserted live or exported as collected financial facts.

## Automated validation
**72 passed; 0 failed**, using native 10.4.32-MariaDB and Flask's test client with disposable restored databases. Actual results: validation/AUTOMATED_TEST_RESULTS.json and .csv. Native FK checks: validation/foreign_key_checks.json.

Coverage includes backup/restore equality, proposed migration/repeat/empty rollback, 1,943-row import, all source/typed FK relationships, canonical ownership, preservation of every original row, repeat-import no-op, injected failure atomicity, changed-row and later-dependency rollback safeguards, exact data/schema restoration, six module routes, security headers, questionnaire save/round trip, CSRF, owner tampering, invalid bank input, preference synchronization, release eligibility, and positive/negative financial evidence cases.

The import/rollback rehearsal sequence took 35.036 seconds, including restore, negative tests and cleanup; it is not a production throughput benchmark. No browser viewport/visual regression test is claimed because no HTML/CSS/layout file was changed. Native Flask response and template rendering were tested.

## Resolved integration concerns
- Package-local numeric ID collisions: remapped to database-generated IDs.
- Stable product-ID collisions: retained old canonical rows; new publication versions stored separately.
- Duplicate import: idempotency plus owned-row integrity verification.
- Partial data load: one InnoDB transaction, tested failure rollback.
- Unsafe rollback: ownership hashes, dependency order and FK refusal preserve later legitimate data.
- Unverified recommendations: existing release views and financial evidence gates remain active.
- Category gaps: NULL/unresolved mappings instead of unsupported taxonomy additions.

## Remaining limitations
Four bank-classification conflicts remain open: SB-002, SB-004, SB-016 and SB-027. There are 61 unmapped category references, missing current effective/validity dates, sparse financial/loan details and unsupported local availability. Staged published claims do not establish currently operating banks, local product offers or complete fee contracts. Named loan details remain JSON claim payloads because the existing schema has no typed loan-detail table. A future typed loan/schema or taxonomy expansion needs a separate proposal and approval.

The migration is DDL and is not transactionally reversible with data import. Keep the three new audit/version tables once they contain run history. Production deployment requires explicit approval, a fresh matching backup/baseline, exact code/package hashes and post-import validation. Operational promotion is a separate review.

## Approval requested
Approve only the three proposed audit/version tables and the tested corroborated staging import. Existing users, preferences, saved banks/comparisons, canonical bank identities, operational tables, public views, recommendation thresholds and application files are outside the write scope. A fresh checkpoint will preserve legitimate additions before any approved deployment.

LIVE_APPROVAL_TEMPLATE.json deliberately says PENDING_USER_APPROVAL and cannot authorize live writes. No live approval artifact has been issued.

Review INTEGRATION_PLAN.md, IMPORT_RECORD_COUNTS.csv, SERVICE_CATEGORY_MAPPING_PROPOSAL.csv, EXISTING_PRODUCT_RECONCILIATION.csv, ROLLBACK_PROCEDURE.md, the SQL migration and actual validation results before deciding.
