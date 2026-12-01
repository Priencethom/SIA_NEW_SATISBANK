# Branch coordinate availability

Completed 2026-11-28 (Asia/Taipei).

- original inventory: **43**.
- canonical identities: **49**.
- approved localities: **48**.
- candidate records: **207**.
- eligible branches: **0**.
- operational branches: **0**.
- confirmed map locations: **0**.
- missing coordinates: **207**.
- eligible bank satisfaction observations: **0**.

The live database has **0 eligible branches and 0 confirmed map locations**. All 207 candidates have missing coordinates and remain unverified/count-only candidates. No locations, distances, branches or ratings were invented for the live page.

There is no eligible overall satisfaction research in the existing runtime reader. A missing rating is N/A, never zero or an onboarding preference score. Populated fixtures with fictional ratings and coordinates are isolated tests, not banking facts.

No approved municipal center coordinate catalog or Pangasinan boundary polygon exists. Manual mode fits eligible branches when present, otherwise retains the documented province overview. The verified UNT reference point is an overview only, not a branch, user location, municipal centroid or boundary. Geographic scope is enforced through approved Pangasinan locality relationships and valid release evidence, not an invented polygon. The page does not infer the user's municipality or claim an outside-province determination.

Browser permissions, secure-context rules, OS settings and internet access remain dependencies. GPS was validated with mocks and the native browser API using CDP virtual coordinates, not independently measured physical device accuracy. Real road routing and Google Maps availability depend on the external service; this enhancement generates and verifies directions links and does not call a paid routing API. Firefox, Safari and physical mobile hardware were not tested.

The runtime reads the approved confirmed-map view, joins actual operational branches and evidence, and validates canonical bank/locality, Pangasinan scope, name/address, finite ranges, operation status, branch dates, coordinate status, release status, operation proof and coordinate proof. Unknown/incomplete/conflicting records are excluded. Multiple branches from the same bank remain separate. Complete keyset retrieval does not impose the legacy 200-row display limit.

[Missing-coordinate inventory](missing_branch_coordinate_inventory.csv) contains only candidate/bank/locality IDs, status and reasons. It is a review inventory, not a promotion or geocoding plan. No CSV/XLSX file is read by the Nearby request path.
