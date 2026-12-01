# Functional and regression validation

Completed on 2026-11-27 (Asia/Taipei client date): **532 passed, 0 failed** across the post-enhancement assertion suites below. Baseline browser checks are separate.

| Suite | Passed | Failed |
|---|---:|---:|
| after_browser | 122 | 0 |
| populated_browser | 35 | 0 |
| statistical_results | 75 | 0 |
| functional_results | 34 | 0 |
| structural_security_results | 36 | 0 |
| regression_cases | 53 | 0 |
| catalog_validation | 7 | 0 |
| source_audit | 8 | 0 |
| local_smoke | 52 | 0 |
| integrity_after | 105 | 0 |
| color_contrast | 5 | 0 |

All mutating account/auth/profile/recommendation tests used disposable restored databases. Research fixtures existed in memory only. Original test definitions were loaded unchanged; the runner redirected imports to this checkout and output to this enhancement directory. The 53 legacy cases include 34 profile/registration, 1 complete authentication flow and 18 recommendation-engine cases.

New functional checks cover validated filters, default/source/demo/private states, scoped combined filters, privacy, generic 503 errors, anonymous/guest access and unrelated route responses. Statistical, structural/security and browser cases are independently recorded. Native server-rendered GET filtering remains available.

Live guest-only tests passed on both existing local ports. Local sequential request times ranged from 36.92 to 227.90 ms in that run. This is a smoke/performance observation, not a concurrent-load or deployment-capacity claim.

Case-level evidence: validation/*_results.json, validation/regression_cases.json, validation/regression_output.txt, validation/after_browser.json, validation/populated_browser.json and validation/local_smoke.json. Validation/test_summary.json is the machine-readable combined summary.
