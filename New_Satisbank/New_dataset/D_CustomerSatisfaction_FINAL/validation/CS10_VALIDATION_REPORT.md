# CS-10 validation report — 2026-11-30

## Result
**Offline preparation and portable staging test: PASS. Live integration: BLOCKED.**

| Check group | Passed | Failed | Blocked |
|---|---:|---:|---:|
| Data / reference / metric validation | 1,014 | 0 | 6 |
| SQLite isolated staging tests | 39 | 0 | 0 |
| Total | 1,053 | 0 | 6 |

Counts are checks executed, not independent survey observations. See `data_checks.csv` and `staging_checks.csv` for individual results. Six blocks cover canonical crosswalk, live schema mapping, MariaDB execution, Flask regression, authenticated human research and operational recommendations.

## Data reconciliation and cleaning
- Preserved all 500 primary simulated survey responses and 392 primary simulated reviews, and all 81 official secondary observations. Exact source values, scores and sentiment labels were not rewritten. No duplicate primary IDs or exact normalized review text duplicates were detected. Blank survey responses represent legitimate missing/inapplicable values; these become NULL in staging.
- Filtered 126 verified-research empty-evidence placeholders from three active summary files: 49 satisfaction, 49 sentiment and 28 service-summary rows. Original rows remain in archived CS09. Active files contain only their intended origin.
- Preserved 150 unverified survey and 130 unverified review records in the untouched source archive only. Verified survey/review/ranking templates have no records. They were not imported.
- Added 2,591 respondent-service link records, derived from multi-select service fields, with distinct preferred, existing-target-bank used, and prospective other/unspecified-bank used relationships. These are not new respondents or evidence of service availability.
- Validated local relationships against 49 provisional banks, 15 provisional service categories, and 48 localities. Actual canonical IDs remain pending. Review service topics are not equated to the canonical service catalog.
- Independently recomputed CS08-v1 metrics using exact rational means, existing-client rules and digital-user eligibility. 345 existing responses meet the core eligibility policy; 5 existing responses do not. Prospective respondents do not score banks. The 34 rank-eligible banks retain competition ranks. Minimum sample sizes: 3 for metric display, 5 for ranking; no imputation. Insufficient digital sample means remain suppressed. Reconciled review sentiment counts against all 49 bank summary records.
- Existing simulated comments/reviews include demographic variation and English, Filipino and Taglish examples. Retained their source wording to preserve consistency. No additional fictional testimony or artificial human provenance was generated. The original secondary source registry is included; sources were not newly re-verified online in this phase.

## Isolated database test
19 staging tables, 6 display views, 6,736 total staged rows (facts, derived subsets, summaries, reference rows and links). Not a count of unique participants. SQLite in-memory execution verified per-table counts, referential integrity, view counts, comparison query, no prospective satisfaction scores, no operational recommendation eligibility, rollback, repeat-import refusal and NULL handling. The MariaDB DDL and import branch are prepared but unexecuted; MariaDB server and actual Flask source/schema were not available. SQLite cannot certify MariaDB compatibility. No live database or application changes were made.

## Remaining gates
See `documentation/CODEX_INTEGRATION_HANDOFF.md`. Actual schema and canonical exports are mandatory before application integration. Human surveys, rights-cleared reviews, local official gaps and independent sentiment-model evaluation from earlier phases remain unresolved for a research/production release. This package is for academic simulated demonstration only.
