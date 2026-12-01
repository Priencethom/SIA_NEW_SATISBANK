# Functional and regression test results

Completed 2026-11-28 (Asia/Taipei).

| Validation | Passed | Failed | Actual results |
|---|---:|---:|---|
| Functional persistence / ownership / failure / restoration | 91 | 0 | [JSON](validation/functional_results.json) |
| Responsive Edge and Chrome | 360 | 0 | [JSON](validation/after_browser.json) |
| Browser actions and cross-screen synchronization | 50 | 0 | [JSON](validation/browser_interactions.json) |
| Concurrent duplicate saves | 5 | 0 | [JSON](validation/concurrency_results.json) |
| Back-navigation saved-state refresh | 8 | 0 | [JSON](validation/revisit_results.json) |
| Preserved authentication/profile/Phase 7 regressions | 53 | 0 | [JSON](validation/regression_cases.json) |
| Encoding/template regressions | 4 | 0 | [JSON](validation/encoding_results.json) |
| Localhost, source syntax and live anonymous/static smoke checks | 29 | 0 | [JSON](validation/supplemental_results.json) |
| Live database/dataset/source preservation | 106 | 0 | [JSON](validation/integrity_after.json) |


Actual check names/outcomes are retained in the linked JSON. Original preserved regression console output is in [regression_output.txt](validation/regression_output.txt); encoding output is in [encoding_output.txt](validation/encoding_output.txt). The historical before capture passed 40 checks and is kept separately.

Every data-modifying test runs against a uniquely named satisbank_rp_test_ disposable restore and temporary accounts; cleanup drops that database in finally. Browser fixture research/classification is in memory only. No fictional account, bookmark, comparison or research was inserted live. Live endpoint smoke checks use only anonymous login redirects and static GETs.

Validation found and resolved a DOM form-action name collision in the new removal fetch and an overly broad target-owner rejection that affected existing Profile tests. Fetch now reads the form action attribute; owner-field rejection is limited to bookmark-related routes. All existing 53 regression tests pass after these corrections. A browser test assumption that Dashboard must always show both saved and unsaved recommendation cards was corrected to check each actual eligible card against the account's saved records.
