# Search and filter validation

Completed 2026-11-28 (Asia/Taipei).

Search matches partial case-insensitive bank names, approved aliases, branch names, actual addresses and localities. Bank, locality, radius and order compose over the full eligible browser catalog; server filtering never truncates that catalog. Current-position radius uses unrounded numeric Haversine km. Manual mode has no origin or distance controls.

Nearest/farthest and A-Z/Z-A orders, radius edges, combined filters, address search, alias search, Clear, Apply, Reset and stale selection clearing passed. Empty states distinguish pending data, selected-bank missing locations, selected-area missing branches, no nearby branches and no matches. Server rejects invalid enums, repeated values, unknown IDs, control characters and oversized search. Queries use parameters.

[Distance/filter cases](validation/distance_results.json), [route checks](validation/functional_results.json), [browser interactions](validation/populated_browser.json), [supplemental checks](validation/supplemental_results.json).
