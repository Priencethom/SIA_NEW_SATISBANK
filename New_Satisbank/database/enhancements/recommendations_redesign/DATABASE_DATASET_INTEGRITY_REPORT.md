# Database, dataset and source integrity

112 preservation assertions pass; zero fail. All database objects, record fingerprints and normalized schemas exactly match the independently captured pre-Recommendations baseline. No table/column/index/view was added, removed or changed, and no live account, preference, saved record, research or dataset was modified.

| Current preserved object | Records |
|---|---:|
| users | 7 |
| user_preferences | 2 |
| sb_saved_banks | 2 |
| sb_saved_comparisons | 0 |
| sb_bank_identities | 49 |
| sb_demo_responses | 150 |
| sb_demo_reviews | 130 |
| sb_secondary_indicators | 0 |

The fresh baseline already contained zero saved comparisons; older phase counts remain historical and were not restored or rewritten. All current legitimate records were preserved. Original/cleaned datasets, logos/images, Phase 9 research, prior review ZIPs, prior reports and unrelated source files retain hashes. Any append-only runtime-log exception is explicitly byte-prefix-verified in validation/runtime_log_exceptions.json.

Modified application scope is four existing paths plus three additions, documented by exact hashes in modified_file_inventory.csv. The original questionnaire/template/CSS/JavaScript, onboarding storage/normalizer, recommendation engine/configuration and shared headers/sidebar remain unchanged. auth.py changes only necessary return/error routing; modules.py integrates the Recommendations context/bookmark action.

The protected backup checksum and DPAPI decryption are verified. Private backup contents, SQL dumps, credentials, hashes of individual passwords and personal records are not copied into review artifacts. integrity_baseline.json and validation/integrity_after.json are sanitized object/file fingerprints and counts.
