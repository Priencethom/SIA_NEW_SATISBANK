# Functional and regression test results

Completed 2026-11-28 (Asia/Taipei).

| Validation | Passed | Failed | Actual result |
|---|---:|---:|---|
| Account / password / onboarding functional checks | 95 | 0 | [JSON](validation/functional_results.json) |
| Responsive Chrome and Edge | 400 | 0 | [JSON](validation/after_browser.json) |
| Real browser dialogs, saves and original wizard | 61 | 0 | [JSON](validation/browser_interactions.json) |
| Account/auth/engine regressions with documented requirement alignment | 53 | 0 | [JSON](validation/regression_cases.json) |
| Original encoding/template tests | 4 | 0 | [JSON](validation/encoding_results.json) |
| Localhost, syntax and artifact checks | 22 | 0 | [JSON](validation/supplemental_results.json) |
| Live record/schema/source preservation | 156 | 0 | [JSON](validation/integrity_after.json) |


Actual named check outcomes are retained in JSON; regression/encoding console results are in [regression_output.txt](validation/regression_output.txt) and [encoding_output.txt](validation/encoding_output.txt). Historical before captures passed 60 checks and remain separate.

Regression accounting is explicit: 49 original tests run unchanged, two existing display assertions use the new mandated Address not provided / Not Currently a Bank Client text, and two historical ignore-target tests are replaced with explicit tampered-account rejection tests. The suite still has 53 checks, including unchanged authentication and Phase 7 engine scenarios. Historical regression source files and reports are preserved.

Data-modifying validation is exclusively in unique satisbank_rp_test_ disposable restores with temporary accounts; cleanup drops the restore in finally. Credential values stay in process memory and are not printed/captured. Live endpoint smoke checks use only anonymous login redirects and static GETs; no live test account is inserted.

No required functional test is blocked by pending schema approval or missing persistence functionality. Physical-device coverage and existing external icon-font availability remain documented limits.
