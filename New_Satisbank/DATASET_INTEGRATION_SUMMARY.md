# SatisBank 2.0 — Dataset Integration Summary

Completed: 2026-11-29, local academic application. **Authorized demonstration/reference data is integrated and the application is running at http://127.0.0.1:5000.** No new tables, schema migration, genuine customer research release or Stage 1 operational release was performed.

## Sources and actual results

| Source | Import/reuse result | Current application use |
|---|---|---|
| `datasets/A_Original/` | Reference only; nothing reimported | Historical material preserved |
| `datasets/B_Bank master & scope/bank_master.csv` | All 49 IDs/names matched existing identities; 49 source-reference records added | Descriptions, websites, contacts and dated source-reported status; canonical names/classes/statuses were not overwritten |
| `datasets/B_Bank master & scope/localities.csv` | All 48 localities matched and reused | Canonical municipality filters and survey alignment |
| `datasets/C_Branches & maps/nearby_banks.csv` | 109 current BM-05 directory records | 50 supplied approximate map pins and 59 address-only records |
| `datasets/D_CustomerSatisfaction/CS09_PROVISIONAL_ACADEMIC_DEMO_RELEASE.zip` | Current working CSVs/policy/manifest extracted to `database/dataset_integration/current/CS09/`; nested archives were not extracted/imported | Current demonstration cohort and source-separated secondary statistics |
| CS09 synthetic survey | 500 new release-prefixed respondents: 350 existing, 150 prospective | Survey distributions and preferences; no synthetic participant became an application user |
| CS09 satisfaction metrics | 500 corresponding metric rows calculated using CS08-v1 and checked against source metrics | 345 eligible existing-client responses; 247 eligible digital users; prospective/incomplete observations do not supply experienced ratings |
| CS09 synthetic reviews | 392 new release-prefixed reviews | Simulated feedback and supplied positive/neutral/negative sentiment; no model training |
| CS09 official secondary data | 81 source-provenance records in existing secondary staging storage | 76 BSP and five PDIC observations displayed separately; compatible annual series only are charted |
| `datasets/E_Services & products/07_Final_Dataset/` | Existing Phase 9 staging/publication data reused; no Phase 8 reimport | 42 currently mapped, supported published products, 27 bank/service combinations and five separately labelled Tonik publications; no verified operational fee records |

The latest user instruction explicitly authorizes eligible CS09 demo and official secondary integration. Its authorization supersedes the package's older offline-only preparation wording for these purposes; that wording and the original archive remain unchanged. It does **not** authorize genuine research release or the pending Stage 1 deployment.

## Scoring and source boundaries

CS08-v1 requires complete core dimensions for experienced satisfaction. Digital experience additionally requires digital use and sufficient digital items. Overall satisfaction is the direct overall item, not the average of dimensions. Bank display requires at least three eligible responses and ranking requires five. **All 34 source ranking identities/exact means/shared competition ranks were reconciled after canonical mapping.** Metrobank and PSBank share rank 1 in this simulated cohort; this is not a genuine bank ranking.

The overall simulated satisfaction mean is **3.5710144928 / 5**, based on **345** eligible existing-client responses. Service quality, trust/security and loyalty use that core cohort; digital banking has **247** valid responses. Missing measurements remain NULL/unavailable.

The existing weighted content-based engine and its coverage/qualification thresholds are retained. Demonstration assessment explicitly uses labelled CS09 measurements, source-supported published categories and BM-05 source-listed accessibility. Neither synthetic records nor published products are assigned VERIFIED status. Financial criteria do not receive numerical matches from pending/unverified rates or fees. Unsupported preferences remain unknown; no perfect match is assigned merely because information is missing. The test account produced 31 qualifying matches for its tested choices, and changing importance weights changed the scores. Actual results depend on the signed-in user's preferences. Read-only checks of the two existing preference records found one assessable recommendation set and one insufficient-evidence result; their records were not changed.

Official secondary observations retain publication, institution, period, units, geography, URL and source-provided verification status. They reside in existing `sb_stage_records` with `data_class=SECONDARY`; no human reviewer, validity period or VERIFIED operational evidence was invented to force them through `sb_secondary_indicators`. Display is authorized publication context, not bank-level satisfaction, solvency or recommendation evidence. PDIC observations are explicitly separate official secondary material.

## Preservation and duplicate handling

- A fresh CurrentUser-DPAPI database checkpoint was created **before integration** at `2026-11-29T14:57:06.425075+00:00`, then restored successfully into an isolated database with all 46 object fingerprints matching.
- Checkpoint reference: `database/dataset_integration/CHECKPOINT_REFERENCE.json`. Protected backup: `.local-backups/dataset_integration/final_review_checkpoint_5747749955634f74be7cea6e85fdd474.dpapi`, SHA-256 `af5d77bcaa833a705dec46c6b3f9edbfd6eef122c429364bab8b8b65768f6cdf`.
- The application source checkpoint is also encrypted; its reference is `database/dataset_integration/SOURCE_BACKUP_REFERENCE.json`. No credentials, password hashes, personal records or decrypted database dump are exported in these reports.
- Native readback compared **19,257 original records across all 40 base tables** with the restored checkpoint; every original row remained unchanged. All **97 foreign keys** passed. The six views and all schema definitions remain unchanged.
- Current users/preferences/saved banks/saved comparisons remain **8 / 2 / 2 / 1**. All **49** canonical bank identities and **17** service categories are preserved.
- The earlier 150 demo respondents/metrics and 130 reviews remain historical records. Every active reader filters the CS09 release, so the cohorts are not combined.
- New respondent/review storage IDs use `CS09:` prefixes; original source IDs remain in payloads. BM-05 retains the original `branch_id` as its directory/import record identity; internal typed candidate IDs use `BM05:` prefixes because some source IDs overlap historical candidate IDs. Historical candidates are not overwritten or shown as duplicate directory entries.
- Dataset IDs, file hashes, unique source-row keys and successful import batches make reruns duplicate-free. A changed file under an already registered release ID is refused. A live rerun added **zero** rows; isolated replay preserved every fingerprint.
- Full dry-run changes were rolled back. Imports use parameterized statements, the existing import advisory lock and one transaction. A failure rolls back the affected import rather than resetting the database. Source registration observation timestamps describe actual file observation/revalidation, not publication dates or human approval dates.
- Existing header/sidebar templates and CSS, authentication templates/CSS, `auth.py` and `onboarding.py` are unchanged. Original source datasets and historical integration packages were not edited.

## Actual database counts

| Table | Before | After |
|---|---:|---:|
| users | 8 | 8 |
| user_preferences | 2 | 2 |
| sb_saved_banks | 2 | 2 |
| sb_saved_comparisons | 1 | 1 |
| sb_bank_identities | 49 | 49 |
| sb_localities | 48 | 48 |
| sb_service_categories | 17 | 17 |
| sb_demo_responses | 150 | 650 |
| sb_demo_metrics | 150 | 650 |
| sb_demo_reviews | 130 | 522 |
| sb_stage_branch_candidates | 207 | 316 |
| sb_stage_bank_evidence | 251 | 300 |
| sb_stage_records | 5,265 | 5,504 |
| sb_source_files | 280 | 286 |
| sb_dataset_registry | 58 | 64 |
| sb_import_batches | 23 | 29 |
| sb_sp_product_versions | 517 | 517 |
| sb_stage_products | 605 | 605 |
| sb_stage_rates | 455 | 455 |
| sb_stage_fees | 558 | 558 |
| sb_source_evidence | 1,956 | 1,956 |
| sb_secondary_indicators | 0 | 0 |
| Operational banks/profiles/products/services/rates/fees | 0 each | 0 each |

All other counts are unchanged. The 500/500/392 CS09 rows are active subsets of the historical-inclusive demo table totals, not 650 current respondents or 522 current reviews. Detailed counts and original-row/FK checks are in `database/dataset_integration/PRESERVATION_RESULT.json`.

## Holds and remaining limitations

**Stage 1 remains pending explicit deployment approval.** Its expected 34 operational banks, 34 profiles, 49 products, 31 services, five Tonik rates and zero fees have not been assumed to exist. No pending classification/category/status correction, Maya rate/date correction, held product or unsupported fee was promoted by this task.

The 42 displayed published products are the currently mapped subset of the 49 supported prepared product identities. Seven depend on pending typed category decisions; they are not force-mapped. Published Tonik disclosures remain explicitly not operationally verified and are excluded from numerical financial recommendations. Unsupported financial fields show Information unavailable, never zero. The copied unsupported balance cap is not displayed as a verified term. Future Stage 1 release must refresh its old baseline/checkpoint, relocated input references and deployment pins after these authorized imports/application changes, restore-test and rehearse the updated packet, and obtain the required explicit approval. This is a release dependency, not a new research phase.

Unresolved survey service occurrences are retained: **ATM services 258, Bills payment 203, Agricultural loans 33**. The 17-category taxonomy has no exact corresponding category, so these were not forced into Personal Loans or Other Banking Services. Quarantined datasets remain excluded. Verified research templates contain **zero** genuine survey/review records.

Map pins are approximate academic demonstrations, not surveyed entrances or confirmation of current operation. Address-only rows have no coordinate or distance. Browser location remains in page memory; no current-user coordinates are stored. Internet access is needed for map tiles and external directions. Supplied review sentiment is synthetic, not an authentic app-review feed. National/sector statistics never become individual-bank ratings.

## Implementation and startup

Reusable importer: `database/dataset_integration/scripts/integrate_datasets.py`.

```powershell
# From the New_Satisbank project root, with XAMPP MariaDB running:
python -B app.py
```

URL: **http://127.0.0.1:5000**. The local server has been restarted with the updated implementation. Academic Demo Mode is the local default. To use the existing strict verified readers instead:

```powershell
$env:SATISBANK_ACADEMIC_DEMO_MODE = '0'
python -B app.py
```

Importer commands, from the same project root:

```powershell
python -B database/dataset_integration/scripts/integrate_datasets.py
python -B database/dataset_integration/scripts/integrate_datasets.py --apply
```

The first command is a rolled-back dry run. `--apply` is for the independently authorized B/BM-05/CS09 scope only and does not deploy Stage 1. No migration file was needed. Implementation inventory: `database/dataset_integration/IMPLEMENTATION_INVENTORY.json`; functional results: `SYSTEM_FUNCTIONALITY_TEST_REPORT.md`.
