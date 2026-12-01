# Database and file integrity

**105 checks passed; zero failed.** Every live database object, normalized schema hash and record fingerprint exactly equals the independently captured pre-Analytics baseline. No table, column, index, view or record was added, removed or modified.

| Preserved object | Current records |
|---|---:|
| users | 7 |
| user_preferences | 2 |
| sb_saved_banks | 2 |
| sb_saved_comparisons | 1 |
| sb_bank_identities | 49 |
| sb_demo_responses | 150 |
| sb_demo_reviews | 130 |
| sb_secondary_indicators | 0 |

All seven users, two preferences, two saved-bank records and the existing saved comparison are preserved, including legitimate additions predating this baseline. No existing address was invented. Original/cleaned datasets, bank logos, Phase 9 evidence, historical baselines and review archives retain their hashes. Dashboard, Bank Profile, Comparison, auth/onboarding and the recommendation engine are unchanged.

Three existing application files changed; five Analytics application files were added. See modified_file_inventory.csv for exact hashes and byte sizes. Protected backup checksum and DPAPI decryption were verified; private backup contents are not copied into review artifacts.

One pre-existing local runtime log appended while running; its original byte prefix matches the old hash. This is a documented append-only exception, not a rewritten research or application artifact. See validation/runtime_log_exceptions.json. Shared-header purpose text, old BOM blank-line removal and native scrollbar/rasterization effects are documented separately from database integrity.

Sanitized before results: integrity_baseline.json (hashes/counts only). Sanitized after results: validation/integrity_after.json. No account values, credentials, password hashes, database dump or private preference payload is included in these reports.
