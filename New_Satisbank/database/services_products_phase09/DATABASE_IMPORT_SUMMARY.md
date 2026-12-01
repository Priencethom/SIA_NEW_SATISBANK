# Database import summary — Phase 09
Status: deployed and validated. Database satisbank_new; import run 1. Validated 2026-11-29 17:58:03 Asia/Taipei.

## Approved dataset reconciliation
- Generic staging records added: 1,943.
- Accepted published claims: 1,183; all retain source scope and raw evidence.
- Product identities with publication versions: 517.
- New canonical staging product rows: 489.
- Existing product identities reused without overwriting: 28.
- Rate projections added: 93.
- Fee/minimum-balance projections added: 462.
- Bank references added: 49; canonical bank identities remain 49.
- Service-reference projections added: 194; existing service categories remain 17.
- Source files added: 222; source evidence added: 1,943.
- Audit run: 1; owned inserted rows: 5,914; ownership-ledger entries: 5,914.
- Category mapping versions: 456 mapped to existing IDs; 61 unresolved.
- Seven rejected fee claims and exact duplicate occurrences excluded.
- Twelve supported historical claims remain separately archived, outside this current-publication staging batch.

These are projections/lineage counts, not additive unique banking claims. Phase 8 workbook totals include legacy references and history; consequently the final database staging totals differ from workbook row totals.

## Complete before-and-after counts
All 46 table/view objects are listed, including unchanged objects. An absent new table has a before count of zero. All original row values and schema definitions are preserved; added rows are owned by run 1.

| Object | Type | Before | After | Added |
| --- | --- | --- | --- | --- |
| sb_bank_aliases | BASE TABLE | 44 | 44 | 0 |
| sb_bank_identities | BASE TABLE | 49 | 49 | 0 |
| sb_confirmed_map_locations | VIEW | 0 | 0 | 0 |
| sb_dataset_registry | BASE TABLE | 57 | 58 | 1 |
| sb_demo_metrics | BASE TABLE | 150 | 150 | 0 |
| sb_demo_responses | BASE TABLE | 150 | 150 | 0 |
| sb_demo_reviews | BASE TABLE | 130 | 130 | 0 |
| sb_import_batches | BASE TABLE | 22 | 23 | 1 |
| sb_import_errors | BASE TABLE | 0 | 0 | 0 |
| sb_legacy_bank_crosswalk | BASE TABLE | 44 | 44 | 0 |
| sb_localities | BASE TABLE | 48 | 48 | 0 |
| sb_onboarding_option_mappings | BASE TABLE | 127 | 127 | 0 |
| sb_operational_banks | BASE TABLE | 0 | 0 | 0 |
| sb_operational_branches | BASE TABLE | 0 | 0 | 0 |
| sb_operational_fees | BASE TABLE | 0 | 0 | 0 |
| sb_operational_products | BASE TABLE | 0 | 0 | 0 |
| sb_operational_profiles | BASE TABLE | 0 | 0 | 0 |
| sb_operational_rates | BASE TABLE | 0 | 0 | 0 |
| sb_operational_services | BASE TABLE | 0 | 0 | 0 |
| sb_product_mapping_decisions | BASE TABLE | 505 | 505 | 0 |
| sb_public_banks | VIEW | 0 | 0 | 0 |
| sb_public_fees | VIEW | 0 | 0 | 0 |
| sb_public_products | VIEW | 0 | 0 | 0 |
| sb_public_rates | VIEW | 0 | 0 | 0 |
| sb_public_services | VIEW | 0 | 0 | 0 |
| sb_saved_banks | BASE TABLE | 2 | 2 | 0 |
| sb_saved_comparisons | BASE TABLE | 1 | 1 | 0 |
| sb_schema_migrations | BASE TABLE | 1 | 1 | 0 |
| sb_secondary_indicators | BASE TABLE | 0 | 0 | 0 |
| sb_service_aliases | BASE TABLE | 42 | 42 | 0 |
| sb_service_categories | BASE TABLE | 17 | 17 | 0 |
| sb_source_evidence | BASE TABLE | 13 | 1956 | 1943 |
| sb_source_files | BASE TABLE | 58 | 280 | 222 |
| sb_sp_import_objects | BASE TABLE | 0 | 5914 | 5914 |
| sb_sp_import_runs | BASE TABLE | 0 | 1 | 1 |
| sb_sp_product_versions | BASE TABLE | 0 | 517 | 517 |
| sb_stage_bank_evidence | BASE TABLE | 202 | 251 | 49 |
| sb_stage_branch_candidates | BASE TABLE | 207 | 207 | 0 |
| sb_stage_fees | BASE TABLE | 96 | 558 | 462 |
| sb_stage_presence | BASE TABLE | 232 | 232 | 0 |
| sb_stage_products | BASE TABLE | 116 | 605 | 489 |
| sb_stage_rates | BASE TABLE | 362 | 455 | 93 |
| sb_stage_records | BASE TABLE | 3322 | 5265 | 1943 |
| sb_stage_service_evidence | BASE TABLE | 1421 | 1615 | 194 |
| user_preferences | BASE TABLE | 2 | 2 | 0 |
| users | BASE TABLE | 8 | 8 | 0 |

CSV counterpart: DATABASE_RECORD_COUNTS_BEFORE_AFTER.csv.
Source manifest and ID reconciliation: deployment/LIVE_IMPORT_RESULT.json.
No current financial records were promoted into operational/public release tables.
