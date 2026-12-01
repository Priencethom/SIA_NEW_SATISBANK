# SatisBank 2.0 Nearby Banks redesign and functional map integration

Completed 2026-11-28 (Asia/Taipei).

Implementation and validation complete within the authorized scope. Bookmarks enhancement and further Phase 9 work were not started. Approval is required before moving beyond this enhancement.

## Resume outcome

The existing correct implementation, protected backup and before captures were preserved. See [implementation progress](IMPLEMENTATION_PROGRESS.md) for recovered work and resolved defects. Real numeric SQL branch IDs and search-hidden municipality synchronization were repaired during continuation.

## All 17 requirements

| # | Requirement | Status |
|---:|---|---|
| 1 | Interactive Leaflet / OSM geographic map | Implemented; live online tile check passed; local Leaflet 1.9.4. |
| 2 | Use My Current Location | Implemented; explicit one-time browser request only, permission and error handling. |
| 3 | Select City or Municipality | Implemented; two modes only, searchable 48-locality canonical selector. |
| 4 | Refresh Location | Implemented; fresh request, accuracy update, one user marker, distances recalculated. |
| 5 | Nearest eligible branch directory | Implemented; complete release-approved set; live verified branch set is empty. |
| 6 | Search | Implemented; bank, approved aliases, branch, actual address and locality; partial/case-insensitive. |
| 7 | Bank filtering | Implemented; 43 reconciled inventory identities, All Banks, canonical Bank Profile deep links. |
| 8 | Municipality filtering | Implemented; 4 cities and 44 municipalities; dropdowns stay synchronized. |
| 9 | Distance filtering | Implemented; All, 1/3/5/10/20 km; current valid GPS only; disabled in manual mode. |
| 10 | Sorting | Implemented; numeric nearest/farthest with GPS; alphabetical A-Z/Z-A in both modes. |
| 11 | Bank logos and names | Implemented; existing canonical names/logos reused; neutral fallback if no logo. |
| 12 | Branch names | Implemented; released branch names only; no inferred candidate branch names. |
| 13 | Branch addresses | Implemented; released actual addresses only; never geocode profile addresses. |
| 14 | Haversine distances | Implemented; R=6371 km, straight-line disclosure, unrounded filtering and sorting. |
| 15 | Overall bank satisfaction | Implemented using the existing evidence-gated Bank Profile research contract; live unavailable/N/A. |
| 16 | Google Maps Directions | Implemented; destination branch coordinates only, api=1, no paid key or user origin. |
| 17 | View Bank Profile | Implemented; canonical bank URL; branch-aware existing reverse View on Map link. |

## Live data and limitations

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

## Design and interaction

Pure white #FFFFFF main and branch cards, soft raised/inner shadows, rounded 16px cards and 10-12px controls. Scoped palette: royal blue #0052CC, slate #102442 and #556984, teal #0F766E, canvas #F4F6FA. Existing Dashboard/Bank Profile hierarchy, button treatment, logos and spacing informed the UI. Shared header/sidebar remain unchanged apart from the required route-supplied page purpose text.

Location selector precedes search/filter card; desktop directory/map use approximately 1:2 columns; tablet/mobile show the map above the directory. Directory has independent scrolling. Manual mode disables GPS distances/radii/nearest sorts, clears user marker/accuracy and uses actual eligible locality branches only. Reset preserves active origin/mode; refresh changes the origin only after another explicit browser request.

Leaflet is locally pinned and integrity-verified; online OSM tiles have attribution. Fit, recenter, zoom, expand/collapse, map resize, bidirectional marker/card selection and tile retry are implemented. Directions use a destination-only Google Maps URL; Bank Profile links retain canonical identity and branch relationships. GPS is temporary in-memory browser data; the profile address is not used.

## Actual validation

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


42 matching/fixture/online screenshots are listed in the screenshot inventory. [Before](screenshots/before/), [after](screenshots/after/), [populated](screenshots/populated/) and [online live empty state](screenshots/live_online_empty.png). Fixture screenshots are visibly labelled and do not represent verified banking facts. Desktop Chrome/Edge viewport emulation passed at all five specified sizes. Physical mobile hardware and GPS accuracy remain unverified.

## Modified application files

Five existing application files changed and twelve paths were added (including Leaflet license/images). Documentation/test scripts are additional files under this enhancement directory. Exact path, byte count and before/after SHA-256 appear in [inventory](modified_file_inventory.csv).

| Path from project root | Change |
|---|---|
| [auth.py](../../../auth.py) | modified |
| [modules.py](../../../modules.py) | modified |
| [nearby_data.py](../../../nearby_data.py) | new |
| [static/css/5-bankInfo/nearby-grid.scoped.css](../../../static/css/5-bankInfo/nearby-grid.scoped.css) | new |
| [static/css/5-bankInfo/nearbyBanks.css](../../../static/css/5-bankInfo/nearbyBanks.css) | modified |
| [static/js/nearby_banks.js](../../../static/js/nearby_banks.js) | new |
| [static/js/nearby_core.js](../../../static/js/nearby_core.js) | new |
| [static/vendor/leaflet-1.9.4/LICENSE](../../../static/vendor/leaflet-1.9.4/LICENSE) | new |
| [static/vendor/leaflet-1.9.4/images/layers-2x.png](../../../static/vendor/leaflet-1.9.4/images/layers-2x.png) | new |
| [static/vendor/leaflet-1.9.4/images/layers.png](../../../static/vendor/leaflet-1.9.4/images/layers.png) | new |
| [static/vendor/leaflet-1.9.4/images/marker-icon-2x.png](../../../static/vendor/leaflet-1.9.4/images/marker-icon-2x.png) | new |
| [static/vendor/leaflet-1.9.4/images/marker-icon.png](../../../static/vendor/leaflet-1.9.4/images/marker-icon.png) | new |
| [static/vendor/leaflet-1.9.4/images/marker-shadow.png](../../../static/vendor/leaflet-1.9.4/images/marker-shadow.png) | new |
| [static/vendor/leaflet-1.9.4/leaflet.css](../../../static/vendor/leaflet-1.9.4/leaflet.css) | new |
| [static/vendor/leaflet-1.9.4/leaflet.js](../../../static/vendor/leaflet-1.9.4/leaflet.js) | new |
| [templates/5-bankInfo/_profile_panel.html](../../../templates/5-bankInfo/_profile_panel.html) | modified |
| [templates/5-bankInfo/nearbyBanks.html](../../../templates/5-bankInfo/nearbyBanks.html) | modified |

## Preservation and database outcome

All live database record fingerprints and schemas match the original Nearby baseline, including seven accounts, two preferences, two saved banks and zero saved comparisons. No unauthorized schema/data edits or candidate promotions occurred. Datasets, logos, Phase 9A research and unrelated application files remain byte-identical. The single previous server-log append is verified and documented in [runtime exceptions](validation/runtime_log_exceptions.json).

Shared shell DOM/styles/geometry passed 20 matched comparisons, with identical sampled interior pixels. The only Bank Profile edit is one branch-ID URL parameter in its existing map link. Original account/auth/recommendation regressions and encoding checks pass.

## Review documents

- [Leaflet / OSM](LEAFLET_OPENSTREETMAP_REPORT.md), [browser GPS](GEOLOCATION_VALIDATION_REPORT.md), [responsive browser report](RESPONSIVE_BROWSER_REPORT.md).
- [Municipalities](MUNICIPALITY_COVERAGE_REPORT.md), [banks](BANK_DIRECTORY_COVERAGE_REPORT.md), [coordinate availability](BRANCH_COORDINATE_AVAILABILITY_REPORT.md), [207 missing-coordinate records](missing_branch_coordinate_inventory.csv).
- [Search / filters](SEARCH_FILTER_VALIDATION_REPORT.md), [distance formula / validation](DISTANCE_CALCULATION_VALIDATION.md), [map/list synchronization](MAP_DIRECTORY_SYNCHRONIZATION_REPORT.md).
- [Satisfaction](BANK_SATISFACTION_INTEGRATION_REPORT.md), [directions](DIRECTIONS_VALIDATION_REPORT.md), [Bank Profile integration](BANK_PROFILE_INTEGRATION_REPORT.md), [privacy / security](LOCATION_PRIVACY_SECURITY_REPORT.md).
- [Functional results](FUNCTIONAL_TEST_REPORT.md), [shell preservation](HEADER_SIDEBAR_PRESERVATION_REPORT.md), [database/dataset integrity](DATABASE_DATASET_INTEGRITY_REPORT.md).
- [Source references](SOURCE_FILE_REFERENCES.md), [local validation guide](LOCAL_VALIDATION_GUIDE.md), [rollback](ROLLBACK_INSTRUCTIONS.md).

All required deliverable categories are mapped in [DELIVERABLES_INDEX.md](DELIVERABLES_INDEX.md). No application issue remains unresolved in the tested scope; verified branch data, eligible research, physical accuracy and external service availability remain explicit limitations.
