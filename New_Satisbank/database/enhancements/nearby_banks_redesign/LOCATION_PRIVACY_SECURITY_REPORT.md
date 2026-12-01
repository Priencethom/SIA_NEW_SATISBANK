# Location privacy and security

Completed 2026-11-28 (Asia/Taipei).

Precise user coordinates exist only in the client closure. Detection is explicit and one-time; there is no watchPosition, location history, localStorage, sessionStorage, account write, application query parameter, analytics event, console location log or server-side GPS submission. Manual mode/page exit clear in-memory position. The registered profile address is never read by Nearby.

The online map provider receives normal area-based tile requests; Google receives branch destination only when its link is chosen. The page discloses internet and map-area privacy implications. This is not a claim that external providers see no network metadata.

Input and canonical relationship validation, parameterized SQL, autoescaped SSR, JSON script escaping, DOM textContent, missing-rating guards and generic database failure handling passed tests. Error details/credentials are not rendered. Test browser profiles are temporary and removed; report data contains only mock GPS fixtures and aggregate integrity hashes/counts, no private accounts or protected backup contents.

[Functional security checks](validation/functional_results.json), [supplemental runtime storage checks](validation/supplemental_results.json), [browser error checks](validation/populated_browser.json).
