# Account ownership and security validation

Completed 2026-11-28 (Asia/Taipei).

Session user ID owns all reads and mutations. Submitted owner/user IDs are rejected on bookmark-related mutation routes; unrelated Profile behavior is preserved. Bank removal binds user+bank; comparison retrieval/deletion binds user+comparison ID. User B cannot list, open or delete User A's saved records. Guests/anonymous users follow the existing login flow. Existing onboarding/session-version checks remain intact.

CSRF is required by the existing auth guard. Mutations use POST. Canonical banks/categories, action enums, confirmation flags, single values and comparison numeric bounds are validated server-side. GET cannot delete. SQL uses parameters. HTML/data attributes use Jinja escaping; dialog names use textContent. Duplicate/pending controls are backed by primary/unique constraints.

Forced commit failures roll back actual bank/comparison inserts in disposable databases. Generic unavailable/error states expose no internal errors or false success. A database retrieval failure shows Unable to Load Bookmarks and N/A totals, not zero or an empty account. Native white dialogs require explicit confirmation; Cancel, Close and Escape do not mutate records; failed removals stay retryable. Native modal focus containment and focus restoration were browser tested.

[Functional isolation/security/rollback cases](validation/functional_results.json), [browser failure/pending cases](validation/browser_interactions.json), [original security-related regressions](validation/regression_cases.json).
