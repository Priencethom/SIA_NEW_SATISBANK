# Bank satisfaction integration

Completed 2026-11-28 (Asia/Taipei).

Nearby reuses bank_profile_data.research and the existing module_data.satisfaction reader. Only eligible overall satisfaction measurements are exposed, with their actual scale, valid observation count and bank-level label. No branch-specific rating is inferred. No synthetic response/review tables, onboarding scores or recommendation percentages are used as satisfaction.

Actual runtime research remains unavailable, so N/A is shown. Isolated in-memory contract fixtures check a fictional 4.5/5, N=25 value and exclude DEMO ONLY material. These fixtures are not published research or persisted live. [Functional cases](validation/functional_results.json), [populated screenshots](screenshots/populated/), [SQL N/A check](validation/sql_integration.json).
