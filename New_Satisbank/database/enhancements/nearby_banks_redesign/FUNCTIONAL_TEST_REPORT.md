# Functional and regression test results

Completed 2026-11-28 (Asia/Taipei).

| Validation | Passed | Failed | Actual result |
|---|---:|---:|---|
| Routes, release eligibility, validation, security | 91 | 0 | [JSON](validation/functional_results.json) |
| Haversine and pure filtering | 29 | 0 | [JSON](validation/distance_results.json) |
| Empty-state responsive Edge | 100 | 0 | [JSON](validation/after_browser.json) |
| Populated Edge / Chrome and virtual browser GPS | 159 | 0 | [JSON](validation/populated_browser.json) |
| Supplemental controls, privacy, live localhost GETs | 23 | 0 | [JSON](validation/supplemental_results.json) |
| Real SQL, numeric IDs, pagination and release gates | 9 | 0 | [JSON](validation/sql_integration.json) |
| Catalog / locality / branch audit | 13 | 0 | [JSON](validation/source_audit.json) |
| Live geographic OSM tiles | 1 | 0 | [JSON](validation/online_map.json) |
| Integrity and preservation | 34 | 0 | [JSON](validation/integrity_after.json) |
| Original auth/profile/recommendation regressions | 53 | 0 | [JSON](validation/regression_cases.json) |
| Original encoding tests | 4 | 0 | [JSON](validation/encoding_results.json) |


Actual check names and outcomes are retained in JSON, with original regression output in [regression_output.txt](validation/regression_output.txt). The historical before capture passed 30 checks and is retained separately; it is not a new feature test. The supplemental group includes one aggregate check for the separately listed four encoding tests; do not add these groups as independent test cases.

Mutation tests run only in unique disposable databases restored from the protected backup, with finally-based removal. Browser branch/research fixtures are in memory. The SQL integration script inserts fictional records only into its disposable restore, verifies all 207 across batches of 37, withholds one and expires another, then checks actual rendering of the remaining 205. No fixture data is inserted live.

The live localhost checks establish a guest session cookie, then issue GETs on both hostnames and ports 5000/5001. They create no account or database records. The separate online tile check is a read-only live guest page.
