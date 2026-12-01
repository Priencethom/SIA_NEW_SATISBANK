# Phase 8 master test plan

The scope includes authentication, all eight onboarding questions, Dashboard, Comparison, Analytics, Recommendations, Bank Profile, Nearby Banks, Saved Banks, Profile, How It Works and navigation/support.

## Isolation and baseline

Capture the complete application and database before edits. Preserve earlier backups, reports, source datasets and the Phase 7 review ZIP. Restore the Phase 8 encrypted archive into a unique disposable database. Compare all object definitions and row fingerprints before testing. All account, preference, bookmark and operational mutations belong to that isolated database.

After testing, remove the test database. Use a live read-only transaction to compare every table/view fingerprint, confirm zero eligible releases and verify foreign-key relationships. Report aggregate counts and fingerprints without personal records or password hashes.

## Functional and integration scenarios

The case inventory in validation/functional_test_cases.csv records final scenario names, preconditions, expected outcomes and status. Existing Phase 5, 6 and 7 tests are loaded into Phase 8 namespaces without changing their source files. Their report outputs are redirected into this phase. Record identifiers and source fixtures retain their established meanings.

The full workflow covers registration, login, all survey steps, atomic save, preference propagation, comparison, explicit synthetic Analytics, recommendation availability, profiles, location availability, bookmarks, editing and logout. Both existing and prospective clients are exercised.

## Algorithm and security boundaries

Rerun the 18 independently reviewed algorithm scenarios. Add positive-weight/configuration validation, nonfinite values, exact 70% coverage and neighboring values, duplicate observations and pagination keys, ambiguous financial descriptions, conflicting prices, empty/large populations and relative-zero explanations.

Use crafted local inputs for SQL injection, XSS, CSRF, ownership, session expiration/revocation and unsafe source URLs. Preserve the formulas, threshold, release gates and hashing rules. Do not promote records to satisfy a test.

## Browser and performance assessments

Test installed Edge and Chrome at 1920×1080, 1366×768, 768×1024, 390×844 and 360×800. Check module width, text containment, controls, focus, navigation, empty states and notification dismissal. Existing isolated wizard and populated-result browser tests add selection/review and fixture coverage. Firefox is documented as unavailable at checked paths.

Measure sequential local route and algorithm timings with three iterations per operation. Record SQL statement counts, environment and minimum/median/maximum values. These are local measurements, not load-test capacity estimates. Four representative palette pairs receive contrast calculations. No participant survey or usability score is invented.

## Defects and exit criteria

Record each confirmed defect, its reproduction, expected/actual behavior, severity, cause, fix, file list and retest. Keep expected pre-fix failures as evidence. After significant fixes rerun the affected cases and regression tests. The final result separates distinct cases from repeated execution counts.

Exit requires passing final executed cases, preserved live fingerprints, no isolated fixtures in the application database, explicit browser/data limitations, documented production security requirements, startup verification and the Phase 9 verification plan. Phase 9 work requires separate approval.

