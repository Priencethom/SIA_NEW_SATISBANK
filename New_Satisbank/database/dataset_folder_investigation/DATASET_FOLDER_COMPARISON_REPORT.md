# Dataset folder comparison and official-source recommendation

Audit date: 2026-11-28 (Asia/Taipei). This investigation is separate from the UI update. It read files and MariaDB metadata only; it did not rename, overwrite, delete, merge, extract to disk, import or release datasets, and did not write database records.

## Recommendation

Keep **datasets/datasets/** as the official existing import baseline, subject to your approval of that designation. Preserve **datasets_updated_1/** as its byte-identical baseline mirror. Treat **datasets_updated_2/** as a supplementary candidate version pending independent source/license/scope review and an approved integration plan. This is a recommendation, not an applied source configuration change. Do not perform a blanket merge or import.

All 144 non-cache files in datasets/datasets/ and datasets_updated_1/ match exactly. All 58 recorded source-file checksums and 57 dataset-registry checksums match the shared baseline carried in all three current folders. None of the 20 added files matches a registered/imported source checksum. Their presence does not populate live system modules automatically.

## Folder identity and comparison

| Location | Non-cache files | Finding |
| --- | ---: | --- |
| datasets_Updated/ | Absent now | Its pre-UI inventory contains 145 files, including one pre-existing cache. Every file has an identical counterpart under datasets_updated_1/. The cache is preserved but excluded from dataset counts. |
| datasets/datasets/ | 144 | Existing source version; byte-identical to updated_1 for every non-cache relative path. |
| datasets_updated_1/ | 144 | Complete byte-identical counterpart of the former folder. |
| datasets_updated_2/ | 164 | 142 unchanged files, two modified workbook packages and 20 added files; zero missing baseline relative paths. |

The before/after path and hash evidence supports a complete relocated/copy-equivalent baseline, but cannot identify who renamed/extracted/resaved the files. The UI implementation did not perform those operations. A separately appearing database/requirements_audit.zip and an Office owner lock file were also outside UI-generated changes and were left untouched.

## Modified workbooks

Two files differ in SHA-256: original/B_Bank master & scope.xlsx and original/E_Services & products.xlsx. Across all 10 and 21 sheets respectively, headers, row counts, row membership, ordered typed cell values, formula expressions and cached values match. Added/removed data rows are zero.

The ZIP/XML package structures differ: Bank master has 30 versus 32 members (shared strings and calculation-chain members added); Services has 40 versus 41 members (shared strings added). Worksheet serialization, styles, themes, relationships and document metadata differ. The Bank master chart is present in both versions. These are not byte-identical source workbooks even though inspected cell contents are unchanged. WORKBOOK_DIFFERENCES.json records the exact member differences.

The enclosed research update report claims original files were preserved byte-for-byte. That claim does not match the two observed local workbook binaries. The evidence does not establish when or by whom the changes occurred; no files were restored or overwritten.

## Added files

| Added relative path in updated_2 | Direct CSV records | Role / limitation |
| --- | ---: | --- |
| cleaned/secondary_data/bsp_cfis_published_indicators.csv | 14 | National published indicators/source PDF; no bank-specific score implied. |
| cleaned/secondary_data/bsp_consumer_complaints_2022.csv | 6 | National published indicators/source PDF; no bank-specific score implied. |
| cleaned/secondary_data/philippine_app_statistics/app_identity_review.csv | 66 | Historical app-level statistics or mapping review; not customer review text, satisfaction or safety. |
| cleaned/secondary_data/philippine_app_statistics/bank_app_statistics_history.csv | 5034 | Historical app-level statistics or mapping review; not customer review text, satisfaction or safety. |
| cleaned/secondary_data/philippine_app_statistics/bank_app_statistics_latest_observed.csv | 17 | Historical app-level statistics or mapping review; not customer review text, satisfaction or safety. |
| cleaned/secondary_data/world_bank_findex_2021_indicators.csv | 9 | National financial inclusion source/aggregate; microdata remains private and is not imported. |
| cleaned/sentiment_training/firecs_test.csv | 3147 | Sentiment training/testing source or derivative; not bank-specific customer evidence. |
| cleaned/sentiment_training/firecs_train.csv | 7334 | Sentiment training/testing source or derivative; not bank-specific customer evidence. |
| cleaned/sentiment_training/firecs_training_exclusions.csv | 6 | Sentiment training/testing source or derivative; not bank-specific customer evidence. |
| original/bsp/2025CFISreport.pdf | Not a direct CSV | National published indicators/source PDF; no bank-specific score implied. |
| original/bsp/annrep2022.pdf | Not a direct CSV | National published indicators/source PDF; no bank-specific score implied. |
| original/firecs/FiReCS_test_set.csv | 3147 | Sentiment training/testing source or derivative; not bank-specific customer evidence. |
| original/firecs/FiReCS_train_set.csv | 7340 | Sentiment training/testing source or derivative; not bank-specific customer evidence. |
| original/firecs/README.md | Not a direct CSV | Sentiment training/testing source or derivative; not bank-specific customer evidence. |
| original/philippine_fintech_app_statistics/archive.zip | Not a direct CSV | Historical app-level statistics or mapping review; not customer review text, satisfaction or safety. |
| original/world_bank/PHL_2021_FINDEX_v02_M_csv.zip | Not a direct CSV | National financial inclusion source/aggregate; microdata remains private and is not imported. |
| original/world_bank/globalfindex2021_microdatacodebook.pdf | Not a direct CSV | National financial inclusion source/aggregate; microdata remains private and is not imported. |
| original/world_bank/questionnaire_globalfindex.pdf | Not a direct CSV | National financial inclusion source/aggregate; microdata remains private and is not imported. |
| research_sources_update/FILE_CHANGES.csv | 20 | Supplementary change documentation; its instructions do not authorize a merge/import. |
| research_sources_update/UPDATE_REPORT.md | Not a direct CSV | Supplementary change documentation; its instructions do not authorize a merge/import. |

The app-statistics archive contains 14 CSV members with 20,359 total snapshot records. The Findex archive contains one CSV with 1,000 records and 114 columns. ARCHIVE_TABLE_COUNTS.csv lists every member, header schema, record count, duplicate count and checksum without exporting individual records. PDF contents and external provenance/licensing were not independently verified in this local comparison.

## Schemas, records and duplicates

The inventory covers 582 direct CSV/workbook-sheet tables across the three folders, plus 15 CSV tables inside the two new archives. TABULAR_SCHEMA_AND_COUNTS.csv provides headers, observed value types, record counts and structural flags for every direct table. Spreadsheet headers use the first nonempty row; presentation/reference sheets may require human interpretation. Formula workbooks are read without recalculation or saving.

No ragged direct CSV/sheet rows were found. Three presentation/reference sheet instances have repeated header labels, including blank labels; these are inspection flags rather than evidence that live SQL tables are invalid.

The original FiReCS training CSV has 7,340 records and two excess exact duplicate records in two groups. Four unique exact (review text, label) pairs occur in both raw training and test splits. The supplied cleaned training file has 7,334 records, the cleaned test file 3,147, and exact pair overlap between those cleaned splits is zero. The exclusions file contains six rows. Near-duplicate detection, domain suitability and model validation were not performed.

There are 143 exact file-content groups repeated across baseline copies and/or processing layers. EXACT_DUPLICATE_FILES.csv lists paths and hashes. Repeated original/processed/cleaned representations are often intentional provenance, not permission to delete them. No deduplication was applied.

FILE_DIFFERENCES.csv lists every unchanged, modified and added path. For compatible matched tables it also records schema equality, before/after row counts, shared rows and added/removed row counts. Raw row values, review text and microdata are not included in these reports.

## Current database and module connections

Runtime screens retrieve MariaDB records through the existing application services; they do not choose a dataset folder dynamically. Identical source hashes can establish content lineage but cannot identify which identical physical folder copy was used historically.

| Module / service | Existing source connection | Current limitation |
| --- | --- | --- |
| Authentication / questionnaire | users, user_preferences, canonical bank/service catalogs and option mappings via onboarding.py | Account data and preferences are separate from research datasets. |
| Dashboard | module_data.py / dashboard_data.py, eligible bank/public sources and genuine satisfaction retrieval contract | Genuine satisfaction observations remain unavailable; no supplement is substituted. |
| Comparison | comparison_data.py / module_data.py, canonical identities, public services/products/rates/fees and existing saved comparisons | Evidence/compatibility gates remain unchanged. |
| Analytics | analytics_sources.py, sb_demo_responses/metrics/reviews and sb_secondary_indicators | Demo data remains explicitly synthetic; secondary indicator table currently empty. |
| Recommendations | recommendations_data.py / recommendation_engine.py / module_data.py, saved preferences and eligible operational evidence | New app statistics, national indicators and FiReCS are not scoring inputs. |
| Bank Profile | bank_profile_data.py / module_data.py, canonical identities and staged inventory lineage plus eligible public facts | Catalog listing does not establish current operation. |
| Nearby Banks | nearby_data.py, sb_localities and sb_confirmed_map_locations / operational branches | No released confirmed map locations currently exist. |
| Bookmarks / Profile | Owned saved-bank/comparison records, users and user_preferences | Not populated from the new research files. |

DATABASE_SOURCE_CONNECTIONS.csv contains all 58 source-file and 57 registry records, recorded paths/checksums/classifications and matching current file paths. MODULE_DATABASE_CONNECTIONS.csv indexes actual source functions and statically visible SQL table references; dynamic SQL adapters are also traced in the module assessment above.

There are 22 successful historical batches: 17 STAGING (3,322 accepted envelopes), two CONTROLLED (59) and three DEMO (430). Stage detail counts include 202 bank evidence rows, 207 branch candidates and 1,421 service-evidence rows. All seven operational banking tables and the inspected public-bank/map views remain empty. These are point-in-time counts, not evidence that the new supplements were loaded.

The existing Phase 4 environment uses DATA = APP / "datasets" and expects flat metadata/cleaned subdirectories. Actual files are under datasets/datasets/metadata and datasets/datasets/cleaned. A future refresh therefore needs an approved path/manifest reconciliation. No importer, dry run, cleaning script or migration was executed during this investigation.

## Proposed next actions requiring approval

1. Confirm datasets/datasets/ as the official existing baseline and document version ownership; retain both other folders.
2. Review the 20 supplementary files for provenance, license, population, period, units and intended use. Do not equate national inclusion, cumulative app statistics or general sentiment text with bank-level satisfaction/safety.
3. Prepare explicit source-to-target mappings and supplementary registry/refresh proposals, then test in isolation before requesting any live import/release authorization.
4. Keep FiReCS offline for approved training/testing work only. Preserve raw duplicates and the supplied exclusion lineage; do not mutate source files.
5. Resolve the existing nested-path importer mismatch only under a separate approved change. No source designation, path edit, merge or import was applied here.

## Integrity and limitations

452 of 452 inspected non-cache source files retained identical hashes through this investigation. No file changed during the comparison passes. Existing Office lock files and caches were preserved and excluded from dataset contents. No protected backup was decrypted and no private row values were exported.

The former folder is assessed from its pre-UI hash inventory and its byte-identical surviving counterpart; it was not recreated. Origin/actor attribution is unavailable. External factual, licensing and bank-evidence verification remains a separate task. Database integrity is additionally reconciled in the UI update final integrity report.
