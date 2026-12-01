# Phase 9A integrity variance report

Research scripts performed no live data/schema or application writes. Final checks detect additions during the review; their origin remains unconfirmed pending user clarification.

## Failed exact-baseline checks

- All live table and view row fingerprints unchanged
- Existing users unchanged
- Existing preferences unchanged
- Only protected Phase 9A backup added outside output directory

## Observed additions

- Users: 5 to 6.
- Preferences: 1 to 2.
- Saved banks: 0 to 1.
- New logo assets:
  - static/images/BankLogo/12_ChinaBankingCorp.jpg
  - static/images/BankLogo/1_ASENSO.png
  - static/images/BankLogo/2_AsiaUnitedBank.png
  - static/images/BankLogo/4_BankofCommerce.jpg
  - static/images/BankLogo/7_BDOUnibank.png
  - static/images/BankLogo/9_BPI.jpg
  - static/images/BankLogo/eastwest.jpg

## Preservation findings

All original five account records and the original saved preference remain byte-equivalent in every field. Comparisons were performed in memory against the DPAPI protected snapshot. No account values, password hashes or personal records were exported.

All preexisting file checksums match. Structural schema hashes match; the raw users DDL fingerprint changes with its AUTO_INCREMENT counter. All bank identities, aliases/crosswalks, 48 localities, staging data and operational/release rows are unchanged. No live operational records or real recommendations were released.

43 validation checks pass; four exact-baseline checks remain failed. These differences are explicitly retained; the original baseline is not reset. No additions are deleted and no backup is restored.

See evidence/baseline_differences.json, evidence/original_account_preference_preservation.json and validation_results.json. Phase 9B has not started.
