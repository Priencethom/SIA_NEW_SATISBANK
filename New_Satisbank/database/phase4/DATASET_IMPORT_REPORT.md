# SatisBank 2.0 — Phase 4 dataset import

## 1. Executive Summary

MariaDB accepted 3,811 source records from 22 datasets. All seven operational tables and six release views contain zero rows. The import preserved five accounts and one preference record.

## 2. Scope of Phase 4

Import of approved controlled, staging, compatibility and synthetic demonstration data. The application and original research inputs retain their baseline fingerprints.

## 3. Existing Database Environment

satisbank_new on 10.4.32-MariaDB, with 36 base tables and six views. The migration ledger contains one existing row. The pipeline reused the configured local database connection. Credentials and grants were unchanged.

## 4. Pre-Import Backup and Integrity

Windows DPAPI CurrentUser protects the backup at .local-backups/phase4/pre_import.dpapi. SHA-256 is 14c41d57ba04a00a512a4fb874056419ea45fd1d9b0a8290852b714f98f01a9f. An isolated restoration reproduced all object definitions, starting counts and protected row fingerprints. The baseline records constraints, foreign-key dependencies and file digests.

## 5. Dataset Readiness Assessment

57 manifest entries cover 2 controlled, 4 staging-only, 19 needing verification, 3 demo, 3 quarantined and 26 reference datasets. Six eligible overlapping files contributed lineage or cross-checks through their canonical representations. All 29 excluded files have manifest metadata only.

## 6. ETL Pipeline Architecture

The importer pins source bytes to the approved manifest and Phase 3 baseline. A staging envelope stores the cleaned row and original provenance fields, including original row numbers where supplied. Source paths are relative to datasets/. Demo tables carry separate envelopes. SQL constraints and one transaction per dataset enforce integrity. Controlled rows have a separate 59-row source index.

## 7. Import Dependency Order

The baseline lists foreign keys read from the server. Registry, source files and evidence precede atomic dataset batches. Each staging envelope precedes its typed child. Identity and locality rows follow their own envelopes in the same transaction. Product decisions follow catalog ownership and precede typed financial facts. Demo metrics follow responses. The batch summary lists actual execution order.

## 8. Controlled Vocabulary Import

17 service categories and 42 exact aliases. Category membership can be used for preference labels. Bank-specific availability requires scoped evidence.

## 9. Bank Identity and Geographic Import

49 original SB identifiers, 202 bank evidence rows, 44 legacy aliases and crosswalk rows (39 resolved and five unresolved). All operating statuses are unknown. The 48 locality summaries and 184 bank/LGU pairs have separate grains. Matching keys and reported counts were compared across the overlapping geographic files.

## 10. Branch Candidate Import

207 candidates retain null latitude and longitude. Eight EastWest locator records carry corroborating evidence. Fifteen BDO Network Bank records link to the November 10, 2025 closure notice. The notice applies to that date. Current operation remains unknown for every candidate.

## 11. Services and Products Import

1,421 service evidence rows represent 539 service-availability and 882 loan-type observations. The source has 289 Available, 18 Not Available, 1,114 Unverified and zero Unknown values. 735 broad categories retain null service IDs. There are 47 catalog products, 69 loan detail rows and 505 product decisions.

## 12. Interest Rate and Fee Import

362 rate rows have 27 owned catalog links and 335 unresolved links. Among 96 fee rows, 32 have owned links and 64 remain unresolved. Unspecified bank disclosures retain BANK scope. Named offerings lacking an exact product retain UNRESOLVED scope. SERVICE scope requires an explicit canonical service and a service-scoped source. Source periods, units, tiers, conditions and value-state strings remain available alongside typed values.

## 13. Synthetic Data Import

150 responses, 150 metrics and 130 reviews are confined to demo tables. Foreign keys bind each metric to a synthetic response. Zero customer records from quarantine entered the database.

## 14. BSP Secondary Data Import

Ten unverified observations retain indicator, publication, unit, year, geography and source URL as SECONDARY staging payloads. The verified indicator table is empty.

## 15. Onboarding Option Mapping Import

127 compatibility rows cover Q1–Q8. Q3 contains 19 vocabulary matches and 30 unsupported choices. Q2 retains five unresolved IDs and the manual Other choice. See [onboarding readiness](validation/ONBOARDING_READINESS.md) for the retrieval plan.

## 16. Dataset-to-Table Reconciliation

3,811 accepted source rows generated 7,414 new database rows, including envelopes, typed children, mappings and governance records. [Dataset reconciliation](validation/dataset_reconciliation.csv) gives each file's counts, processing decision and final destination totals. Repeating an entire successful batch skips it by checksum. No duplicate source row was rejected.

## 17. Final Database Table Record Counts

| Object | Before | After | Added |
|---|---:|---:|---:|
| sb_bank_aliases | 0 | 44 | 44 |
| sb_bank_identities | 0 | 49 | 49 |
| sb_confirmed_map_locations | 0 | 0 | 0 |
| sb_dataset_registry | 0 | 57 | 57 |
| sb_demo_metrics | 0 | 150 | 150 |
| sb_demo_responses | 0 | 150 | 150 |
| sb_demo_reviews | 0 | 130 | 130 |
| sb_import_batches | 0 | 22 | 22 |
| sb_import_errors | 0 | 0 | 0 |
| sb_legacy_bank_crosswalk | 0 | 44 | 44 |
| sb_localities | 0 | 48 | 48 |
| sb_onboarding_option_mappings | 0 | 127 | 127 |
| sb_operational_banks | 0 | 0 | 0 |
| sb_operational_branches | 0 | 0 | 0 |
| sb_operational_fees | 0 | 0 | 0 |
| sb_operational_products | 0 | 0 | 0 |
| sb_operational_profiles | 0 | 0 | 0 |
| sb_operational_rates | 0 | 0 | 0 |
| sb_operational_services | 0 | 0 | 0 |
| sb_product_mapping_decisions | 0 | 505 | 505 |
| sb_public_banks | 0 | 0 | 0 |
| sb_public_fees | 0 | 0 | 0 |
| sb_public_products | 0 | 0 | 0 |
| sb_public_rates | 0 | 0 | 0 |
| sb_public_services | 0 | 0 | 0 |
| sb_saved_banks | 0 | 0 | 0 |
| sb_schema_migrations | 1 | 1 | 0 |
| sb_secondary_indicators | 0 | 0 | 0 |
| sb_service_aliases | 0 | 42 | 42 |
| sb_service_categories | 0 | 17 | 17 |
| sb_source_evidence | 0 | 13 | 13 |
| sb_source_files | 0 | 58 | 58 |
| sb_stage_bank_evidence | 0 | 202 | 202 |
| sb_stage_branch_candidates | 0 | 207 | 207 |
| sb_stage_fees | 0 | 96 | 96 |
| sb_stage_presence | 0 | 232 | 232 |
| sb_stage_products | 0 | 116 | 116 |
| sb_stage_rates | 0 | 362 | 362 |
| sb_stage_records | 0 | 3322 | 3322 |
| sb_stage_service_evidence | 0 | 1421 | 1421 |
| user_preferences | 1 | 1 | 0 |
| users | 5 | 5 | 0 |

## 18. Data Quality Validation

346 checks passed and 0 failed across dry run, isolation and live execution. Repeated checks are counted once per environment. The isolated test deliberately rejected an invalid alias, recorded its row, rolled back the whole batch, retried and exercised the existing authentication and survey integration test. Numeric amounts and NULLs were compared with source values.

## 19. Rejected and Unresolved Records

Zero live rows rejected. The isolated failure has its own evidence. There are 404 unresolved distinct financial or legacy identity relationships (399 product and five legacy). Five Q2 mappings repeat the same unresolved bank choices. Q3's 30 unsupported values, Q2 Other and 735 broad service evidence rows are tracked separately in [mapping exceptions](validation/unresolved_mappings.csv).

## 20. Source Verification Results

13 previously reviewed source entries have field-scoped assessments. Three support historical identity, locator presence or a dated closure. No fresh external verification was performed. The source verification log preserves review dates, URLs and original assessments.

## 21. Operational Release Protection

The operational tables, verified secondary indicators and six eligibility views have zero rows. There are zero confirmed map locations. Synthetic responses and national statistics supply no verified bank satisfaction rating.

## 22. Existing User and Preference Integrity

Five users before and after. One preference record before and after. Row fingerprints and table definitions matched. Phase 3 baseline verification also covered authentication, frontend, onboarding and recommendation files.

## 23. Import Reproducibility and Recovery

See [recovery instructions](RECOVERY.md). A lock serializes Phase 4 runs. The source path and hash identify each batch. A retry reuses a failed batch and skips successful batches. Baseline and backup are never overwritten. Restore into a separate empty database for comparison.

## 24. Remaining Limitations

Current bank operation, geographic coordinates, broad service categories, named offerings and time-sensitive disclosures need scoped evidence. Raw demo metric precision is retained in JSON alongside DECIMAL(10,6) display values. The protected backup requires the original Windows user profile.

## 25. Readiness for Phase 5

Controlled vocabulary, identity lookups and compatibility mappings are ready for review. Verified bank-specific comparisons remain unavailable. Phase 5 requires separate approval.

## 26. Files Created or Modified

The Phase 4 scripts, validation reports, this report and recovery guide are under database/phase4/. The encrypted backup is outside version control. The directory inventory is in [files.csv](validation/files.csv).
