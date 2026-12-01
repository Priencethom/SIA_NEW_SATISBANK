# SatisBank 2.0 — Phase 3 Database Schema Report

Implemented 27 November 2026 (Asia/Taipei). Scope: database schema only. Phase 4 dataset import/integration has not started.

## 1. Executive Summary

Implemented **34 new InnoDB tables and 6 release views** in the existing satisbank_new database on **10.4.32-MariaDB**. The existing two account/preference tables remain exactly unchanged, yielding 36 tables total. **Zero dataset records were imported**. Only the version ledger contains one schema-migration metadata entry.

Protected full SQL backup creation and restore were tested. **38 isolated checks passed**, including migration idempotence, rollback/reapplication, guarded refusal of rollback with data, foreign keys, ownership, lineage, map release, missing fees, demo segregation and unsupported options. **17 read-only authentication compatibility checks passed**. Five existing users and one saved preference record have identical before/after schema and record fingerprints.

The 49 canonical bank identities and 44 legacy identifiers remain in their unchanged CSV sources. The new identity/crosswalk tables are empty because Phase 3 does not authorize their import. No present-day bank operating status, locator listing, financial terms or synthetic record was promoted as verified.

## 2. Backup and Integrity Baselines

Backup: `New_Satisbank/.local-backups/phase3/pre_phase3_backup.sql`. It contains the complete pre-Phase-3 table definitions and all six account/preference rows. It contains confidential user records/password hashes, so do not share it. No connection credentials are embedded. The directory Windows ACL is restricted to the current Windows account and the existing .gitignore excludes .local-backups/. Backup content is never printed in reports.

Separate Phase 3 baseline: `validation/phase3_integrity_baseline.json`. It records table/record SHA-256 fingerprints, backup checksum and fingerprints of all pre-existing non-backup application/dataset files. The Phase 2 baseline was not reset or edited. Restore into an isolated temporary database reproduced the full original schema/data fingerprints.

## 3. Final Table Inventory and Rationale

The 24-table sketch was not forced. The final 34-table addition separates six governance/provenance tables, eight staging tables (shared row envelope plus seven typed subtypes), seven identity/vocabulary/compatibility tables, one mapping-decision table, seven operational release tables, one saved-bank relation, three physically separate demo tables and one secondary-indicator table. This avoids duplicate raw JSON columns in every subtype while keeping financial/location constraints typed.

| Existing table | Records | Preservation |
| --- | --- | --- |
| users | 5 | Definition and every record unchanged |
| user_preferences | 1 | Definition and saved questionnaire JSON unchanged |

| New table | Records | Justification |
| --- | --- | --- |
| sb_schema_migrations | 1 | Version ledger; Phase 3 inserts migration metadata only |
| sb_dataset_registry | 0 | Future manifest-backed registration; not authorization to import |
| sb_source_files | 0 | Immutable path/hash lineage for CSVs, documents and captured sources |
| sb_import_batches | 0 | Readiness and cohort routing; quarantined imports and direct operational imports disallowed |
| sb_import_errors | 0 | Row-level import/validation monitoring |
| sb_source_evidence | 0 | Field-scoped, dated evidence; locator and historical closure cannot prove current operation |
| sb_stage_records | 0 | Shared typed staging envelope with immutable row/hash lineage; no demo or quarantined payloads |
| sb_bank_identities | 0 | Canonical SB identity registry; no presumption of confirmed active bank status |
| sb_bank_aliases | 0 | Unresolved aliases/legacy IDs preserve NULL canonical identity; no updates to existing preferences |
| sb_legacy_bank_crosswalk | 0 | Unresolved aliases/legacy IDs preserve NULL canonical identity; no updates to existing preferences |
| sb_service_categories | 0 | Controlled taxonomy only; does not assert bank availability |
| sb_service_aliases | 0 | Explicit controlled-service alias relationships |
| sb_onboarding_option_mappings | 0 | Future option compatibility; importance weights are preferences, unsupported labels retained |
| sb_localities | 0 | Locality vocabulary; municipality centers are never branch coordinates |
| sb_stage_bank_evidence | 0 | Unverified master/classification/profile/license evidence |
| sb_stage_branch_candidates | 0 | 207 nullable-coordinate candidate slots; evidence dimensions remain independent |
| sb_stage_service_evidence | 0 | Four-state source availability with nullable broad/unsupported category mappings |
| sb_stage_products | 0 | Unverified catalog and loan information; preserves original product identities |
| sb_stage_rates | 0 | Unverified scoped financial facts; mapping correctness does not verify financial terms |
| sb_stage_fees | 0 | Unverified scoped financial facts; mapping correctness does not verify financial terms |
| sb_stage_presence | 0 | Reported locality counts stay separate from verified locations |
| sb_product_mapping_decisions | 0 | 505 catalog/rate/fee crosswalk decisions; unresolved relationships retain NULL |
| sb_operational_banks | 0 | Active-bank release requires bank-specific current-operation proof |
| sb_operational_profiles | 0 | Reviewed profile subset, distinct from raw incomplete assertions |
| sb_operational_services | 0 | Verified availability; taxonomy membership does not imply availability |
| sb_operational_products | 0 | Verified product release requires independent term evidence and same-bank identity |
| sb_operational_rates | 0 | Verified scoped disclosures; missing/undisclosed amounts stay NULL, never default zero |
| sb_operational_fees | 0 | Verified scoped disclosures; missing/undisclosed amounts stay NULL, never default zero |
| sb_operational_branches | 0 | Map release requires independent verified current-operation and coordinate evidence |
| sb_saved_banks | 0 | Unique user/bank saves; no integration with existing frontend in Phase 3 |
| sb_demo_responses | 0 | Physically separate synthetic cohort; cannot act as verified research |
| sb_demo_metrics | 0 | Physically separate synthetic cohort; cannot act as verified research |
| sb_demo_reviews | 0 | Physically separate synthetic cohort; cannot act as verified research |
| sb_secondary_indicators | 0 | National historical series remains separate from individual bank satisfaction |

No verified customer-satisfaction research table was created: current provenance/consent does not justify a genuine research dataset. Future research design should require genuine collection/consent evidence first. Loan-detail raw fields are retained through staging JSON; a future typed loan-operational extension requires reviewed semantics and a separately approved migration.

## 4. Actual Manifest Readiness Enforcement

The actual Phase 2 cleaned_dataset_manifest.csv was inspected and fingerprinted before migration. Its counts match the approval:

| Readiness | Entries |
| --- | --- |
| DEMO ONLY | 3 |
| NEEDS VERIFICATION | 19 |
| QUARANTINED | 3 |
| READY FOR IMPORT | 2 |
| REFERENCE ONLY | 26 |
| STAGING ONLY | 4 |

Only service_taxonomy.csv and service_aliases.csv are READY FOR IMPORT, and neither was imported. sb_dataset_registry stores future manifest/hash/classification snapshots. sb_import_batches uses a composite FK to require exact registry readiness/classification and CHECK constraints to enforce routing: READY controlled data → CONTROLLED; eligible banking/secondary data → STAGING; DEMO ONLY synthetic data → DEMO; reference material → REFERENCE metadata only. QUARANTINED batches and direct OPERATIONAL import targets are disallowed.

The schema cannot independently inspect a CSV or establish truth. Phase 4 must load registry metadata only from the approved manifest, recheck hashes, and enforce the separate import approval. Root/DDL-capable operators can bypass controls; no existing credentials or account privileges were changed during this schema-only phase.

## 5. Staging and Operational Boundaries

All staging rows carry source_file, source_row, source_sha256, file identity, dataset/batch, raw_payload JSON, verification status and mapping status. Path/hash composite FKs reject mismatched lineage. Typed subtypes carry normalized bank/product/service/location/financial fields and an entity-type FK; a BANK row cannot silently masquerade as a BRANCH subtype. Raw unsupported categories and source claims remain available even when canonical mappings are NULL.

Canonical bank identity does not mean confirmed operation. sb_bank_identities defaults to UNKNOWN status. sb_operational_banks requires an active identity and VERIFIED CURRENT_BANK_OPERATION evidence for that same bank. Operational products/services/rates/fees require appropriately scoped VERIFIED evidence. Product-to-bank composite FKs enforce ownership in staging and operational layers. Stage IDs also match bank ownership when a release row references its typed source.

Approval/evidence fields express a human-reviewed assertion; SQL cannot determine whether an evidence URL or reviewer claim is genuine. Independent review and appropriately scoped source snapshots remain Phase 4 prerequisites. Deletion/identity updates are restricted by default FK behavior, not automatic cascades into user data.

## 6. Bank and Onboarding Identity Compatibility

The schema supports all 49 SB- identifiers without renumbering, 44 legacy identifiers, 39 prepared resolved mappings and five unresolved identifiers. Unresolved canonical_bank relationships remain NULL; CHECK constraints reject assigning a canonical bank while status remains UNRESOLVED/AMBIGUOUS. Multiple legacy aliases may reference the same canonical identity without deleting the original codes.

Unresolved legacy values remain: family-savings-bank, bank-of-pangasinan, pr-bank, rural-bank-of-pangasinan, rural-bank-of-san-fabian. No guessed mappings were created. All 49 current operational statuses remain unconfirmed in the source data; there are no operational bank records in the database.

Onboarding mappings support all eight questions, the 127 prepared option rows and 30 unsupported service options. Unsupported options cannot acquire a forced bank/service/canonical/importance mapping. Importance weights are constrained to 1–5 and remain preference mappings, not customer satisfaction. Existing user_preferences.responses JSON was not rewritten or normalized in place.

## 7. Branch and Confirmed Map Eligibility

All 207 candidates can be staged with nullable coordinate pairs. Facility type, locator corroboration, historical closure date, current operating status, coordinate verification, hours and four independent evidence references remain separate. The eight source-correlated EastWest locator listings do not create operational branches. Historical closures do not set permanent current closure automatically.

An operational branch requires independently VERIFIED CURRENT_BRANCH_OPERATION evidence for its own bank. LOCATOR_LISTING and DATED_CLOSURE evidence fail the composite FK when used in that role. Coordinate proof must independently have VERIFIED COORDINATES scope for the same bank. Map approval requires a BRANCH facility, a valid coordinate pair, VERIFIED coordinate status and non-null coordinate proof. Missing coordinates, out-of-range coordinates and attempts to approve a coordinate-less branch were tested.

Confirmed-map reads must use sb_confirmed_map_locations, which also requires currently valid bank, branch and coordinate evidence. Expired evidence removes eligibility even if a stored release flag remains APPROVED. There are no confirmed map rows. This is a database boundary for future integration; the existing map/frontend implementation was not modified.

## 8. Services, Products, Rates and Fees

Future capacity covers 17 service categories, 42 explicit aliases, 1,421 bank-service evidence rows, 47 catalog product IDs, 505 mapping crosswalk rows, 362 rate rows and 96 fee rows. No hard table-size limits or fake rows were added to represent these counts.

Availability uses Available / Not Available / Unknown / Unverified independently of verification status. Broad/unsupported services may have NULL service_id while retaining the original category. Financial scope distinguishes BANK / SERVICE / PRODUCT / UNRESOLVED. Existing valid mappings (27 rate rows, 32 fee rows) are not treated as verified financial terms; 335 rate and 64 fee product relationships remain unresolved in the files.

Raw rate/fee descriptions, units, annual/monthly values, rate ranges, tiers, currency, conditions, dates, disclosure state and nullable numeric amounts have explicit columns or source JSON. No automatic annualization or zero substitution is performed. Undisclosed/missing/unknown fee amounts must remain NULL; inserting zero while those disclosure states apply is rejected. Balances/initial deposits remain nullable, with their original disclosure descriptions in source JSON.

Operational product-scoped rate/fee views also require a currently released product. Evidence and row validity windows control publication; a structurally valid mapping cannot by itself release stale or unverified terms.

## 9. Research, Demo and Secondary Data

sb_demo_responses, sb_demo_metrics and sb_demo_reviews are physically separate tables with mandatory DEMO ONLY/SYNTHETIC/DEMO constraints. They support 150/150/130 future synthetic rows without creating verified research outputs. Demo metrics join only demo respondents. Synthetic batches cannot feed banking staging. All demo tables are empty in Phase 3.

The 430 quarantined customer records were not imported and have no application research storage destination in this schema. Quarantined batch attempts were rejected in isolation. No satisfaction rating table/view derives verified findings from demo or unverified observations. sb_secondary_indicators separately stores national/historical series with geography/unit/year and appropriate evidence, not institution satisfaction scores.

## 10. Dataset-to-Table Mapping

Complete CSV mapping: docs/dataset_to_table_mapping.csv. All 57 manifest entries are covered, including derived files and the four original metadata CSVs. Overlapping coverage representations and raw/reference worksheets are not blindly duplicated as operational tables. Mapping rows are documentation only and did not populate registry/import tables.

| Dataset | Readiness | Available rows | Future target |
| --- | --- | --- | --- |
| cleaned/services_and_products/service_taxonomy.csv | READY FOR IMPORT | 17 | sb_service_categories (Phase 4 only) |
| cleaned/services_and_products/service_aliases.csv | READY FOR IMPORT | 42 | sb_service_aliases (Phase 4 only) |
| cleaned/onboarding_mappings/bank_id_crosswalk.csv | STAGING ONLY | 44 | sb_stage_records + sb_legacy_bank_crosswalk + reviewed sb_bank_aliases |
| cleaned/bank_master_and_scope/bank_classification.csv | NEEDS VERIFICATION | 49 | sb_stage_records + sb_stage_bank_evidence |
| cleaned/bank_master_and_scope/bank_master.csv | NEEDS VERIFICATION | 49 | sb_stage_records + sb_stage_bank_evidence; sb_bank_identities identity-only in Phase 4 |
| cleaned/bank_master_and_scope/bank_official_profiles.csv | NEEDS VERIFICATION | 49 | sb_stage_records + sb_stage_bank_evidence |
| cleaned/bank_master_and_scope/branch_presence_matrix.csv | NEEDS VERIFICATION | 184 | sb_stage_records + sb_stage_presence |
| cleaned/bank_master_and_scope/digital_bank_coverage.csv | NEEDS VERIFICATION | 6 | sb_stage_records + sb_stage_bank_evidence |
| cleaned/bank_master_and_scope/operating_license_verification.csv | NEEDS VERIFICATION | 49 | sb_stage_records + sb_stage_bank_evidence |
| cleaned/bank_master_and_scope/pangasinan_geographic_coverage.csv | NEEDS VERIFICATION | 48 | sb_localities + sb_stage_records + sb_stage_presence (review canonical overlap) |
| cleaned/bank_master_and_scope/reference/d001_d006_completion.csv | REFERENCE ONLY | 22 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| cleaned/bank_master_and_scope/reference/data_quality_report.csv | REFERENCE ONLY | 12 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| cleaned/bank_master_and_scope/reference/sources_references.csv | REFERENCE ONLY | 15 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| cleaned/branches_and_locations/branch_candidates.csv | NEEDS VERIFICATION | 207 | sb_stage_records + sb_stage_branch_candidates |
| cleaned/branches_and_locations/locality_evidence.csv | NEEDS VERIFICATION | 184 | sb_stage_records + sb_stage_presence |
| cleaned/branches_and_locations/reference/completion.csv | REFERENCE ONLY | 5 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| cleaned/branches_and_locations/reference/map_requirements.csv | REFERENCE ONLY | 6 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| cleaned/branches_and_locations/reference/sources_and_qa.csv | REFERENCE ONLY | 11 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| cleaned/secondary_data/BSP_Secondary_Data.csv | NEEDS VERIFICATION | 10 | sb_stage_records (SECONDARY); sb_secondary_indicators only after scoped verification |
| cleaned/customer_satisfaction/reference/Ethics_and_Privacy.csv | REFERENCE ONLY | 7 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| cleaned/customer_satisfaction/reference/Provenance_Checks.csv | REFERENCE ONLY | 19 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| cleaned/customer_satisfaction/reference/Questionnaire.csv | REFERENCE ONLY | 20 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| cleaned/customer_satisfaction/reference/README.csv | REFERENCE ONLY | 16 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| cleaned/customer_satisfaction/quarantined/Unverified_Metrics.csv | QUARANTINED | 150 | NO APPLICATION DATABASE IMPORT; retain restricted files outside database |
| cleaned/customer_satisfaction/quarantined/Unverified_Responses.csv | QUARANTINED | 150 | NO APPLICATION DATABASE IMPORT; retain restricted files outside database |
| cleaned/customer_satisfaction/quarantined/Unverified_Reviews.csv | QUARANTINED | 130 | NO APPLICATION DATABASE IMPORT; retain restricted files outside database |
| cleaned/customer_satisfaction/synthetic_demo/Synthetic_Metrics.csv | DEMO ONLY | 150 | sb_demo_metrics |
| cleaned/customer_satisfaction/synthetic_demo/Synthetic_Responses.csv | DEMO ONLY | 150 | sb_demo_responses |
| cleaned/customer_satisfaction/synthetic_demo/Synthetic_Reviews.csv | DEMO ONLY | 130 | sb_demo_reviews |
| cleaned/services_and_products/bank_coverage.csv | NEEDS VERIFICATION | 49 | reference/derived coverage; do not duplicate bank identity facts |
| cleaned/interest_rates_and_fees/fees_and_balances.csv | NEEDS VERIFICATION | 96 | sb_stage_records + sb_stage_fees |
| cleaned/interest_rates_and_fees/interest_rates.csv | NEEDS VERIFICATION | 362 | sb_stage_records + sb_stage_rates |
| cleaned/services_and_products/loan_product_details.csv | NEEDS VERIFICATION | 69 | sb_stage_records + sb_stage_products; loan ID/amount/eligibility details retained in raw_payload until reviewed typed extension |
| cleaned/services_and_products/loan_types.csv | NEEDS VERIFICATION | 49 | sb_stage_records + sb_stage_service_evidence (unsupported subtypes nullable) |
| cleaned/services_and_products/pangasinan_lgu_matrix.csv | NEEDS VERIFICATION | 184 | sb_stage_records + sb_stage_presence (reconcile duplicate representation) |
| cleaned/services_and_products/pangasinan_lgu_summary.csv | NEEDS VERIFICATION | 48 | reference overlap; derive a view after reconciliation |
| cleaned/services_and_products/product_catalog.csv | NEEDS VERIFICATION | 47 | sb_stage_records + sb_stage_products |
| cleaned/services_and_products/reference/change_log.csv | REFERENCE ONLY | 23 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| cleaned/services_and_products/reference/completion.csv | REFERENCE ONLY | 7 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| cleaned/services_and_products/reference/data_dictionary.csv | REFERENCE ONLY | 9 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| cleaned/services_and_products/reference/data_quality_summary.csv | REFERENCE ONLY | 16 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| cleaned/services_and_products/reference/historical_offers.csv | REFERENCE ONLY | 5 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| cleaned/services_and_products/reference/newly_collected_raw_data.csv | REFERENCE ONLY | 16 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| cleaned/services_and_products/reference/raw_earlier_rates.csv | REFERENCE ONLY | 337 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| cleaned/services_and_products/reference/raw_earlier_services.csv | REFERENCE ONLY | 44 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| cleaned/services_and_products/reference/raw_updated_rates.csv | REFERENCE ONLY | 336 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| cleaned/services_and_products/reference/raw_updated_services.csv | REFERENCE ONLY | 43 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| cleaned/services_and_products/reference/source_provenance.csv | REFERENCE ONLY | 205 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| cleaned/services_and_products/reference/validation.csv | REFERENCE ONLY | 166 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| cleaned/services_and_products/service_availability.csv | NEEDS VERIFICATION | 49 | sb_stage_records + sb_stage_service_evidence; choose canonical derived evidence to avoid duplication |
| cleaned/services_and_products/bank_service_evidence.csv | STAGING ONLY | 1421 | sb_stage_records + sb_stage_service_evidence |
| cleaned/services_and_products/product_mapping_crosswalk.csv | STAGING ONLY | 505 | sb_stage_records + sb_product_mapping_decisions |
| cleaned/onboarding_mappings/onboarding_option_mappings.csv | STAGING ONLY | 127 | sb_stage_records + sb_onboarding_option_mappings |
| metadata/data_dictionary.csv | REFERENCE ONLY | 612 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| metadata/data_quality_report.csv | REFERENCE ONLY | 47 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| metadata/dataset_manifest.csv | REFERENCE ONLY | 47 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |
| metadata/sources_and_references.csv | REFERENCE ONLY | 3423 | NO OPERATIONAL TABLE; file reference only; optional source metadata after Phase 4 approval |

## 11. Versioned Migration and Rollback

Version: V003_001. Additive DDL: migrations/V003_001__dataset_architecture.sql. Complete schema-only bootstrap (existing + new tables, no data): final_schema.sql. The migration never ALTERs/DROPs existing users or user_preferences. The schema_migrations row records the exact migration SHA-256; idempotent reapplication validates the version/hash and expected objects.

MySQL/MariaDB DDL implicitly commits. The runner therefore requires the preserved backup and baseline, the exact SQL having passed isolated tests, the expected actual manifest, and a schema lock. An interrupted partial apply is rejected rather than overwritten; review partial objects and use guarded cleanup/recovery.

Rollback SQL: rollback/U003_001__dataset_architecture.sql. Run it through scripts/migrate.py rollback, which refuses rollback if any Phase 3 data table contains records. It drops views and only the new empty objects in reverse dependency order, preserving both original tables and records. It must not be used as a data-preserving rollback after Phase 4 imports. Guarded refusal with populated fixtures, empty-schema rollback and reapplication were tested. The live schema was left applied; it was not rolled back.

The first live apply completed its DDL, then surfaced an unread-result error while releasing the migration lock. That runner cleanup bug was fixed by consuming the release result. The subsequent guarded idempotent run exited successfully; schema/record integrity and zero dataset rows were revalidated. No migration error remains unresolved.

## 12. Validation Results

Isolated result: 38/38 passed. All fixtures used an explicitly generated sb_phase3_test_* database restored from the backup; no fixture rows were inserted into the application database. The temporary database was removed.

| Check | Result | Evidence |
| --- | --- | --- |
| Full protected backup restores original schema and all records | PASS |  |
| Additive migration applies | PASS |  |
| Migration is idempotent | PASS |  |
| Original tables preserved by isolated migration | PASS |  |
| Unresolved legacy relationship remains NULL | PASS |  |
| Unresolved legacy mapping cannot fabricate canonical relationship | PASS | Rejected with MariaDB error 4025 |
| Invalid bank FK rejected | PASS | Rejected with MariaDB error 1452 |
| Quarantined dataset import is rejected | PASS | Rejected with MariaDB error 4025 |
| Readiness cannot be forged against dataset registry | PASS | Rejected with MariaDB error 1452 |
| Raw lineage hash mismatch rejected | PASS | Rejected with MariaDB error 1452 |
| Invalid service alias FK rejected | PASS | Rejected with MariaDB error 1452 |
| Product-to-bank mismatch in staged rate rejected | PASS | Rejected with MariaDB error 1452 |
| Undisclosed fee and balance stay NULL | PASS |  |
| Undisclosed fee cannot be silently zero | PASS | Rejected with MariaDB error 4025 |
| Wrong staging subtype rejected | PASS | Rejected with MariaDB error 1452 |
| Unverified branch supports missing coordinates and unknown operation | PASS |  |
| Out-of-range staging coordinates rejected | PASS | Rejected with MariaDB error 4025 |
| Unknown bank cannot become operational | PASS | Rejected with MariaDB error 1452 |
| Locator evidence cannot verify bank operation | PASS | Rejected with MariaDB error 1452 |
| Current-operation proof cannot be reused for another bank | PASS | Rejected with MariaDB error 1452 |
| Historical closure cannot verify current branch operation | PASS | Rejected with MariaDB error 1452 |
| Locator listing cannot verify current branch operation | PASS | Rejected with MariaDB error 1452 |
| Map release without verified coordinates rejected | PASS | Rejected with MariaDB error 4025 |
| Missing-coordinate fixture never appears on confirmed map | PASS |  |
| Fully qualified isolated fixture appears on release view | PASS |  |
| Expired coordinate evidence removes map eligibility | PASS |  |
| Duplicate user/bank save rejected | PASS | Rejected with MariaDB error 1062 |
| Unsupported option cannot acquire forced service mapping | PASS | Rejected with MariaDB error 4025 |
| Importance weight outside 1–5 rejected | PASS | Rejected with MariaDB error 4025 |
| Synthetic cannot use operational banking staging | PASS | Rejected with MariaDB error 4025 |
| Demo label cannot become genuine research | PASS | Rejected with MariaDB error 4025 |
| Synthetic response does not create verified products/analytics | PASS |  |
| Rollback refuses populated Phase 3 tables | PASS |  |
| Existing records unchanged after all fixture tests | PASS |  |
| Rollback drops only empty Phase 3 objects | PASS |  |
| Rollback restores original database object/data fingerprints | PASS |  |
| Migration reapplies after tested rollback | PASS |  |
| Reapply still preserves authentication tables | PASS |  |

Live compatibility: 17/17 passed. These are read-only template/session/guest/authorization checks, not a full password-login test using a user’s credentials. Existing hashes and all account fields were preserved exactly.

| Read-only auth path | HTTP status | Result |
| --- | --- | --- |
| /login | 200 | PASS |
| /register | 200 | PASS |
| /forgot-password | 200 | PASS |
| /privacy-policy | 200 | PASS |
| /terms-and-conditions | 200 | PASS |
| guest /dashboard | 200 | PASS |
| guest /comparison | 200 | PASS |
| guest /analytics | 200 | PASS |
| guest /bank-profile | 200 | PASS |
| guest /nearby-banks | 200 | PASS |
| guest /how-it-works | 200 | PASS |
| guest /survey | 302 | PASS |
| guest /profile | 302 | PASS |
| guest /recommendations | 302 | PASS |
| guest /save-banks | 302 | PASS |
| existing authenticated /dashboard | 302 | PASS |
| existing authenticated /survey | 200 | PASS |

No dataset import, frontend redesign, questionnaire behavior change, recommendation change, dashboard/comparison/analytics/map integration or authentication modification was performed. Existing session/login behavior remains backed by unchanged original tables.

The complete final_schema.sql bootstrap was additionally executed in a fresh isolated database: 36 tables and six views were created successfully without inserting records. SVG/XML syntax was checked; Mermaid source is supplied separately.

## 13. Entity Relationship Diagram and Data Dictionary

Full Mermaid ERD source: docs/schema_erd.mmd. Standalone offline SVG table-relationship diagram: docs/schema_erd.svg. The SVG shows tables/PKs and FK links; the Mermaid source and data dictionary contain the complete attributes and nullable/unique relationship cardinalities. No external diagram service was needed.

Introspected database dictionary: docs/DATA_DICTIONARY.md and docs/data_dictionary.csv. FK/index exports: docs/foreign_keys.csv and docs/indexes.csv. The complete final_schema.sql contains schema only; it is a bootstrap artifact for an EMPTY database, not an upgrade command for the live system.

## 14. Remaining Limitations and Phase 4 Prerequisites

- Dataset import remains unapproved and unperformed, including the two READY controlled-vocabulary files.
- All banking facts and candidate location/financial details still need the documented Phase 2 source verification and mapping review. Schema constraints cannot prove factual truth.
- Existing dashboard/map/profile/recommendation code still reads its old data sources. The six new release views are not wired into those modules during this phase.
- Scoped evidence is bank-specific; exact branch/product source matching must also be reviewed and recorded in the evidence summary/source-stage link before promotion. A reviewer must not reuse evidence for the wrong facility/product within the same bank.
- Controlled vocabularies/canonical identities permit directly curated rows; source imports must populate source/batch/stage provenance according to the Phase 4 importer. Optional provenance fields are not permission to omit audit trails for imported mappings.
- Existing database connection privileges were preserved. Phase 4 should use least-privilege importer/reviewer/read-only application roles and restrict operational reads to eligibility views; an administrator can override schema safeguards.
- Future verified human research requires a separately justified consent/provenance schema. There is no verified customer research dataset to import now.
- The full rollback SQL is intentionally blocked once Phase 3 tables contain data. After Phase 4, use a reviewed forward/data-preserving migration and new backups instead.

## 15. Deliverable Locations and Commands

| Deliverable | Location relative to New_Satisbank |
| --- | --- |
| Confidential full backup | .local-backups/phase3/pre_phase3_backup.sql |
| Schema-only bootstrap | database/phase3/final_schema.sql |
| Versioned migration | database/phase3/migrations/V003_001__dataset_architecture.sql |
| Guarded rollback SQL | database/phase3/rollback/U003_001__dataset_architecture.sql |
| Data dictionary | database/phase3/docs/DATA_DICTIONARY.md; data_dictionary.csv |
| ERD and Mermaid source | database/phase3/docs/schema_erd.svg; schema_erd.mmd |
| Dataset/table mapping | database/phase3/docs/dataset_to_table_mapping.csv |
| Eligibility rules | database/phase3/docs/DATA_ELIGIBILITY_RULES.md |
| Existing record integrity report | database/phase3/validation/EXISTING_RECORD_INTEGRITY_REPORT.md |
| Schema/test utilities | database/phase3/scripts/ |
| Validation and integrity proof | database/phase3/validation/ |
| This report | database/phase3/DATABASE_SCHEMA_REPORT.md |

From New_Satisbank:

```powershell
python database/phase3/scripts/test_schema.py       # isolated database only; removes fixtures
python database/phase3/scripts/migrate.py apply    # idempotent; already applied
python database/phase3/scripts/inspect_schema.py   # read-only live checks and dictionary export
python database/phase3/scripts/report_schema.py    # refresh this report
```

Do not rerun common.py to reset the baseline or overwrite the protected backup; it deliberately refuses existing artifacts. build_schema.py rebuilds additive SQL artifacts; if SQL changes, test that exact version before any migration. Do not execute final_schema.sql against the populated live database.

## 16. Completion and Existing Record Integrity

The final live database contains 36 tables and six views. All 33 new non-ledger tables contain zero records; the migration ledger contains one metadata row. Existing records remain five users and one preference. Existing table definitions, account/preference data and all pre-existing application/dataset files match the Phase 3 baseline. The Phase 2 baseline is unchanged.

Phase 3 is complete within the documented constraints. **Wait for explicit approval before Phase 4 — Dataset Import and Integration.**
