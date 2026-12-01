# UI update final integrity report

Date: 2026-11-28 (Asia/Taipei). Pre-change root inventory and read-only database fingerprints were captured before any UI edits. app.py was backed up with Windows CurrentUser DPAPI before the approved storage changes; no protected database backup was opened.

| Check | Result |
| --- | --- |
| Existing source/configuration files modified | 25, all listed and authorized |
| Application files added | 8, all listed |
| Application files removed | 0 |
| Unexplained existing content changes | [] |
| Database row fingerprint changes | [] |
| Database schema fingerprint changes | [] |
| Live tables/views | 43 |
| Former dataset paths with byte-identical surviving counterparts | 145 |
| UI-performed dataset content writes / imports | 0 / 0 |
| Live logical database writes / migrations | 0 / 0 |

## Database evidence

Each fingerprint pass used START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY, followed by SELECT/SHOW only and rollback/close. Values were hashed in memory into whole-object digests; private records/passwords/configuration values were not exported. Temporary test databases are separate from satisbank_new.

| Object | Before records | After records | Rows match | Schema matches |
| --- | --- | --- | --- | --- |
| sb_bank_aliases | 44 | 44 | True | True |
| sb_bank_identities | 49 | 49 | True | True |
| sb_confirmed_map_locations | 0 | 0 | True | True |
| sb_dataset_registry | 57 | 57 | True | True |
| sb_demo_metrics | 150 | 150 | True | True |
| sb_demo_responses | 150 | 150 | True | True |
| sb_demo_reviews | 130 | 130 | True | True |
| sb_import_batches | 22 | 22 | True | True |
| sb_import_errors | 0 | 0 | True | True |
| sb_legacy_bank_crosswalk | 44 | 44 | True | True |
| sb_localities | 48 | 48 | True | True |
| sb_onboarding_option_mappings | 127 | 127 | True | True |
| sb_operational_banks | 0 | 0 | True | True |
| sb_operational_branches | 0 | 0 | True | True |
| sb_operational_fees | 0 | 0 | True | True |
| sb_operational_products | 0 | 0 | True | True |
| sb_operational_profiles | 0 | 0 | True | True |
| sb_operational_rates | 0 | 0 | True | True |
| sb_operational_services | 0 | 0 | True | True |
| sb_product_mapping_decisions | 505 | 505 | True | True |
| sb_public_banks | 0 | 0 | True | True |
| sb_public_fees | 0 | 0 | True | True |
| sb_public_products | 0 | 0 | True | True |
| sb_public_rates | 0 | 0 | True | True |
| sb_public_services | 0 | 0 | True | True |
| sb_saved_banks | 2 | 2 | True | True |
| sb_saved_comparisons | 1 | 1 | True | True |
| sb_schema_migrations | 1 | 1 | True | True |
| sb_secondary_indicators | 0 | 0 | True | True |
| sb_service_aliases | 42 | 42 | True | True |
| sb_service_categories | 17 | 17 | True | True |
| sb_source_evidence | 13 | 13 | True | True |
| sb_source_files | 58 | 58 | True | True |
| sb_stage_bank_evidence | 202 | 202 | True | True |
| sb_stage_branch_candidates | 207 | 207 | True | True |
| sb_stage_fees | 96 | 96 | True | True |
| sb_stage_presence | 232 | 232 | True | True |
| sb_stage_products | 116 | 116 | True | True |
| sb_stage_rates | 362 | 362 | True | True |
| sb_stage_records | 3322 | 3322 | True | True |
| sb_stage_service_evidence | 1421 | 1421 | True | True |
| user_preferences | 2 | 2 | True | True |
| users | 7 | 7 | True | True |

## Source, configuration and dataset evidence

FILE_MODIFICATION_REPORT.csv lists the 33 application/configuration entries with before/after SHA-256. Protected backups and existing source outside that list are preserved. Header/sidebar component files, original datasets, engine/configuration, statistics/ranking sources, auth.py and onboarding.py retain their baseline hashes. New image storage configuration and the declared Pillow dependency are explicitly approved changes, not unexplained configuration drift.

The output snapshots cover 2243 pre-change paths and 2434 post-change paths outside this report directory. The difference includes authorized investigation artifacts and concurrent external activity; counts alone do not imply deletion of dataset contents.

The 145 missing old datasets_Updated paths match datasets_updated_1 byte-for-byte. The new datasets_updated_2 tree is preserved and separately inventoried. database/requirements_audit.zip and Office owner lock files appeared outside UI-authored actions and were not altered. Actor attribution is unavailable. Current unreadable lock-file paths: ["datasets_updated_2/original/~$D_Customer satisfaction.xlsx"]. These temporary owner files are excluded from data-content guarantees.

The separate dataset investigation verified 452 non-cache file hashes before/after, compared workbooks/CSV schemas and record counts, read ZIP members in memory, and made no dataset or live database writes. It recommends the existing datasets/datasets baseline without applying any folder/configuration/import changes.

## Limits and cleanup

Point-in-time snapshots cannot prevent later user edits. Browser tests deliberately blocked external HTTPS and used temporary fictional identities, not actual bank claims or human usability participants. Temporary source fixtures, images and browser profiles were cleaned by their test contexts. Existing caches and user Office lock files were not deleted.
