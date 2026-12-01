# Account ownership validation

Completed 2026-11-28 (Asia/Taipei).

Authenticated session ID owns account retrieval, updates, password changes and questionnaire writes. Guest/anonymous requests follow the original login guard; incomplete onboarding still follows the existing survey guard.

New Profile/survey target-account parameters (user_id, owner_id, id, user, role) are explicitly rejected rather than used or silently accepted. No user can select another account by query/form. This is stricter than the historical Profile behavior, which securely ignored target fields; two legacy regression expectations were deliberately replaced to verify the new explicit rejection contract. Original historical files are not modified.

Existing CSRF, session-version checks, parameterized SQL, safe HTML/JSON output, row locking, current-password confirmation, uniqueness and transaction rollback remain intact. No account or preference deletion feature was added.

[Ownership/CSRF/escape/rollback cases](validation/functional_results.json), [updated security regressions](validation/regression_cases.json).
