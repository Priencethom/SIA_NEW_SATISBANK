# SatisBank 2.0 — System Functionality Test Report

Date: 2026-11-29. **78 essential functional/browser checks passed, zero failed.** Data-changing account/bookmark/preference tests ran against an isolated database restored from the protected checkpoint. The updated application was also checked read-only as a guest in its actual running server at **http://127.0.0.1:5000**.

## Actual module results

| Module | Functionality and actual displayed result | Result |
|---|---|---|
| Authentication | Registration, login, onboarding redirect, missing-CSRF rejection; isolated account only | PASS |
| Onboarding | Saved actual test-account choices; changing importance weights changed matching scores | PASS |
| Dashboard | Five source-derived dimensions; overall **3.57/5**, **345** eligible observations, **247** digital observations; simulated top banks and shared rankings | PASS |
| Comparison | Two/three-bank requests, category filter, current simulated ratings/feedback, supported products, Service Explorer, source-qualified service ordering and preference flags | PASS |
| Save Comparison | Saved with the account owner; reversed bank selection order did not create a duplicate | PASS |
| Analytics | **500** active respondents: **350 existing / 150 prospective**; CS08 eligible statistics; distributions, sentiment, service/preference filters and descriptive results | PASS |
| Analytics browser filtering | Actual AJAX filter submission updated scoped results; no JavaScript exception | PASS |
| Preferences/expectations | Source-derived selection factors, accessibility preferences and prospective expectations shown separately from experienced satisfaction | PASS — actual server readback |
| Official secondary analysis | All **81** source observations, including **76 BSP and five PDIC**; compatible annual series only; official sources separate from synthetic scores | PASS — actual server readback |
| Recommendations | Existing weighted engine; 31 qualifying results for tested choices, scores changed with weights; missing financial criteria stayed unscored | PASS |
| Bank Profile | Searchable 49-bank demo directory; selected-bank ratings, rank, feedback, reference description/contact/status, published products and branches | PASS |
| Published financial data | Five Tonik publications separately labelled not operationally verified; unsupported fees unavailable; no financial score from those publications | PASS |
| Bank Safety Insights | No synthetic safety/solvency score or false confirmed-operation claim; existing strict operation-evidence gate retained | PASS |
| Nearby Banks | **109** directory rows, **50** Leaflet markers; supplied approximate pins only, **59** address-only rows | PASS |
| Geolocation | Actual browser permission-granted test and denied test; client-side Haversine distances and nearest sorting; address-only distance remains unavailable | PASS |
| Nearby filters | Municipality filtering and supplied address-based directions/profile links; OpenStreetMap attribution retained | PASS |
| Saved Banks | Account-scoped save, view and remove | PASS |
| Profile | Edit name/address and change password; login with changed password | PASS |
| How It Works | Current CS09, CS08-v1, matching, source separation, map limitations and pending financial release explained | PASS |
| Responsive layouts | Dashboard, Comparison, Analytics, Bank Profile, Nearby Banks and Recommendations at **1366×768** and **390×844**, no document-width overflow or JavaScript exception | PASS |
| Import replay | Full dry-run rollback, successful isolated import, exact duplicate-free replay; live rerun inserted zero additional records | PASS |
| Integrity | All **97** FK relationships valid; all **19,257** original rows matched across **40** base tables; schema unchanged | PASS |
| Verified Data Mode | Synthetic measurements absent from strict readers and explicit verified-research Analytics | PASS |
| Original application preservation | Header/sidebar/authentication templates and CSS unchanged; 8 users, 2 preferences, 2 saved banks, 1 saved comparison preserved | PASS |

## Browser and test evidence

The existing browser harness launched a fresh temporary Microsoft Edge profile against the actual Flask application and native MariaDB data. Account mutations used the restored isolated database; the separate running-server readback used only a guest session. Browser geolocation was supplied a clearly isolated test position, not fabricated branch coordinates. JavaScript exceptions/unhandled rejections were monitored, and page results, markers and AJAX behavior were inspected in the browser.

- `database/dataset_integration/FUNCTIONALITY_TEST_RESULTS.json`: 78 individual results.
- `database/dataset_integration/BROWSER_TEST_ENVIRONMENT.json`: actual browser/version and viewports.
- `database/dataset_integration/LIVE_BROWSER_READBACK.json`: actual localhost server checks, 81 secondary rows, 50 markers, zero JavaScript exceptions.
- `database/dataset_integration/FINAL_TARGETED_CHECKS.json`: source observation dates, rollback/replay and all 34 source exact ranking means/ties reconciled.
- `database/dataset_integration/PRESERVATION_RESULT.json`: complete actual counts and original-record preservation.
- `database/dataset_integration/IMPLEMENTATION_INVENTORY.json`: changed application files and source hashes.

Browser coverage was Microsoft Edge on Windows, including desktop and mobile viewport emulation; no physical-phone, Safari or Firefox certification is claimed. External map availability depends on internet access and provider availability. No new test framework or research phase was introduced.

## Issues fixed

- Replaced empty-only research presentation with explicitly labelled CS09 demonstration adapters; genuine research evidence gates remain separate.
- Prevented historical/current cohort mixing by release-scoped reads and namespaced storage IDs.
- Applied CS08 completeness, digital-use and minimum-sample rules; preserved exact shared rankings.
- Removed the old coordinate-only directory restriction so address-only branches remain visible; corrected null-distance sorting, map fitting and marker generation.
- Kept supplied Google directions URLs based on branch names/addresses instead of silently replacing them with approximate-coordinate destinations.
- Fixed explicit verified Analytics leaking demonstration aggregates through a shared reader.
- Enabled official secondary observations without fabricating operational evidence metadata; widened the old BSP-only host guard to include authorized official PDIC sources.
- Added clear source-reported/published/demo labels, prospective expectation analysis and unavailable-data handling within existing layouts.
- Preserved held Stage 1 records and excluded financial publications from numerical demonstration recommendations.

Initial harness setup issues were corrected before the passing run: checkpoint namespace configuration, CSRF renewal after registration, enabling CDP Page events, and an incorrect DOM ancestor selector in the final readback. They did not affect live account records. Zero-valued source-registration dates introduced by the permissive legacy column default were corrected only for this task's six registrations using actual file revalidation times; future inserts explicitly set UTC observation time, and targeted replay checks passed.

## Remaining limitations

Stage 1 deployment still requires explicit approval; live operational banking tables remain empty. Current demo pages can show supported publications, but those are not verified current offers. Seven prepared products still depend on pending category links. Three unsupported survey service labels remain unresolved. Genuine verified customer responses/reviews remain zero. No unavailable rate, fee, rating or coordinate was invented.

One of the two existing saved-preference records remains below the engine's evidence-coverage requirements; this is reported as insufficient supporting information rather than receiving an arbitrary score. The existing user preferences were not edited to force a result. Synthetic feedback is not an authentic app-review feed, and official national statistics are not bank-level satisfaction or safety evidence.

## Startup

With XAMPP MariaDB running, open a terminal in `New_Satisbank`:

```powershell
python -B app.py
```

Open **http://127.0.0.1:5000**. The updated local application is currently running with Academic Demo Mode as the default. Reusable essential tests:

```powershell
python -B database/dataset_integration/scripts/test_functionality.py
```

These restore a protected checkpoint into a random guarded temporary database and drop that isolated database afterward; they do not create test accounts in the live database.
