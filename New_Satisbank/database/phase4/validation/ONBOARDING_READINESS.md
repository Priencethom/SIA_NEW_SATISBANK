# Onboarding integration readiness

| Question | Resolved | Unresolved | Unsupported |
|---|---:|---:|---:|
| Q1 | 2 | 0 | 0 |
| Q2 | 39 | 5 | 1 |
| Q3 | 19 | 0 | 30 |
| Q4 | 10 | 0 | 0 |
| Q5 | 5 | 0 | 0 |
| Q6 | 5 | 0 | 0 |
| Q7 | 5 | 0 | 0 |
| Q8 | 6 | 0 | 0 |

Phase 5 can retrieve identity choices from sb_bank_identities and join historical selections through sb_legacy_bank_crosswalk. Keep unresolved IDs and Other visible with their original labels. An identity lookup supplies a name only.

For Q3, join resolved sb_onboarding_option_mappings.service_id to sb_service_categories. sb_service_aliases supports exact vocabulary matching. Use sb_public_services for verified bank-specific availability. Its current result is empty. The full option-by-option basis, including all 30 unsupported Q3 values, is in [onboarding_mappings.csv](onboarding_mappings.csv).

Q1 records a client declaration. Q4 and Q8 record preferences. Q5–Q7 are importance weights from 1 to 5. All eight questions can preserve their existing values until a separately approved application integration.
