"""Build documentation from actual completed validation artifacts."""
import csv,json
from pathlib import Path
OUT=Path(__file__).resolve().parents[1];APP=OUT.parents[2]
def read(name):return json.loads((OUT/"validation"/name).read_text(encoding="utf-8"))
def doc(name,title,body):(OUT/name).write_text("# "+title+"\n\nCompleted 2026-11-28 (Asia/Taipei).\n\n"+body.strip()+"\n",encoding="utf-8")
groups=[
 ("Routes, release eligibility, validation, security","functional_results.json"),
 ("Haversine and pure filtering","distance_results.json"),
 ("Empty-state responsive Edge","after_browser.json"),
 ("Populated Edge / Chrome and virtual browser GPS","populated_browser.json"),
 ("Supplemental controls, privacy, live localhost GETs","supplemental_results.json"),
 ("Real SQL, numeric IDs, pagination and release gates","sql_integration.json"),
 ("Catalog / locality / branch audit","source_audit.json"),
 ("Live geographic OSM tiles","online_map.json"),
 ("Integrity and preservation","integrity_after.json"),
 ("Original auth/profile/recommendation regressions","regression_cases.json"),
 ("Original encoding tests","encoding_results.json")]
table="| Validation | Passed | Failed | Actual result |\n|---|---:|---:|---|\n"
for label,name in groups:
    data=read(name);assert data["failed"]==0,(name,data["failed"])
    table+=f"| {label} | {data['passed']} | {data['failed']} | [JSON](validation/{name}) |\n"
integrity=read("integrity_after.json");audit=read("source_audit.json");browser=read("populated_browser.json")
with (OUT/"modified_file_inventory.csv").open(encoding="utf-8") as f:inventory=list(csv.DictReader(f))
filetable="| Path from project root | Change |\n|---|---|\n"+"\n".join(f"| [{r['path']}](../../../{r['path']}) | {r['status']} |" for r in inventory)
requirements=[
 ("Interactive Leaflet / OSM geographic map","Implemented; live online tile check passed; local Leaflet 1.9.4."),
 ("Use My Current Location","Implemented; explicit one-time browser request only, permission and error handling."),
 ("Select City or Municipality","Implemented; two modes only, searchable 48-locality canonical selector."),
 ("Refresh Location","Implemented; fresh request, accuracy update, one user marker, distances recalculated."),
 ("Nearest eligible branch directory","Implemented; complete release-approved set; live verified branch set is empty."),
 ("Search","Implemented; bank, approved aliases, branch, actual address and locality; partial/case-insensitive."),
 ("Bank filtering","Implemented; 43 reconciled inventory identities, All Banks, canonical Bank Profile deep links."),
 ("Municipality filtering","Implemented; 4 cities and 44 municipalities; dropdowns stay synchronized."),
 ("Distance filtering","Implemented; All, 1/3/5/10/20 km; current valid GPS only; disabled in manual mode."),
 ("Sorting","Implemented; numeric nearest/farthest with GPS; alphabetical A-Z/Z-A in both modes."),
 ("Bank logos and names","Implemented; existing canonical names/logos reused; neutral fallback if no logo."),
 ("Branch names","Implemented; released branch names only; no inferred candidate branch names."),
 ("Branch addresses","Implemented; released actual addresses only; never geocode profile addresses."),
 ("Haversine distances","Implemented; R=6371 km, straight-line disclosure, unrounded filtering and sorting."),
 ("Overall bank satisfaction","Implemented using the existing evidence-gated Bank Profile research contract; live unavailable/N/A."),
 ("Google Maps Directions","Implemented; destination branch coordinates only, api=1, no paid key or user origin."),
 ("View Bank Profile","Implemented; canonical bank URL; branch-aware existing reverse View on Map link.")]
reqtable="| # | Requirement | Status |\n|---:|---|---|\n"+"\n".join(f"| {i} | {name} | {status} |" for i,(name,status) in enumerate(requirements,1))
counts="\n".join(f"- {key.replace('_',' ')}: **{value}**." for key,value in audit["counts"].items())
limitations="""The live database has **0 eligible branches and 0 confirmed map locations**. All 207 candidates have missing coordinates and remain unverified/count-only candidates. No locations, distances, branches or ratings were invented for the live page.

There is no eligible overall satisfaction research in the existing runtime reader. A missing rating is N/A, never zero or an onboarding preference score. Populated fixtures with fictional ratings and coordinates are isolated tests, not banking facts.

No approved municipal center coordinate catalog or Pangasinan boundary polygon exists. Manual mode fits eligible branches when present, otherwise retains the documented province overview. The verified UNT reference point is an overview only, not a branch, user location, municipal centroid or boundary. Geographic scope is enforced through approved Pangasinan locality relationships and valid release evidence, not an invented polygon. The page does not infer the user's municipality or claim an outside-province determination.

Browser permissions, secure-context rules, OS settings and internet access remain dependencies. GPS was validated with mocks and the native browser API using CDP virtual coordinates, not independently measured physical device accuracy. Real road routing and Google Maps availability depend on the external service; this enhancement generates and verifies directions links and does not call a paid routing API. Firefox, Safari and physical mobile hardware were not tested."""
doc("IMPLEMENTATION_PROGRESS.md","Resume and implementation progress","""Recovered the interrupted state from the original 43-section prompt, existing modified/new files, protected pre-redesign backup, integrity baseline, earlier command/test output and matching before screenshots. Did not recapture or replace the baseline or restart the implementation.

Already completed at resume: scoped HTML/CSS, two-mode GPS/map client, release eligibility reader, branch-aware profile link, local Leaflet assets, backup and before captures, partial automated checks.
Remaining at resume: actual numeric database-key contract validation, populated browser tests, real SQL integration, final preservation checks and complete documentation.
Completed during continuation: accepted numeric branch IDs as canonical public strings, repaired manual selector synchronization after locality search, completed Edge/Chrome and localhost testing, source audit, real SQL pagination validation, unchanged regression suite, online map check and this report set.

Resolved code issues: (1) SQL BIGINT branch IDs were rejected by the interrupted text-only eligibility filter; now normalize positive integers at the public boundary. (2) A locality hidden by manual search could not be selected from the filter dropdown; now restore canonical options and synchronize both controls. (3) Desktop column specificity was corrected in the earlier partial implementation so all four filters fit the desktop row.
Test harness corrections: radio-only selector excludes the hidden mode field; div markers use title rather than nonexistent alt; distance label assertion includes 'away'; Node helper path corrected. These were test defects, not reasons to redesign working UI.
No application implementation issue remains open in the tested scope. Verified-data and physical-device limitations remain as documented.""")
doc("SOURCE_FILE_REFERENCES.md","Application source references",filetable+"\n\nApplication files remain in their live project paths; this directory contains documentation and validation references. SHA-256 and byte counts are in [modified_file_inventory.csv](modified_file_inventory.csv). No shared header/sidebar file was modified.")
doc("FUNCTIONAL_TEST_REPORT.md","Functional and regression test results",table+"""

Actual check names and outcomes are retained in JSON, with original regression output in [regression_output.txt](validation/regression_output.txt). The historical before capture passed 30 checks and is retained separately; it is not a new feature test. The supplemental group includes one aggregate check for the separately listed four encoding tests; do not add these groups as independent test cases.

Mutation tests run only in unique disposable databases restored from the protected backup, with finally-based removal. Browser branch/research fixtures are in memory. The SQL integration script inserts fictional records only into its disposable restore, verifies all 207 across batches of 37, withholds one and expires another, then checks actual rendering of the remaining 205. No fixture data is inserted live.

The live localhost checks establish a guest session cookie, then issue GETs on both hostnames and ports 5000/5001. They create no account or database records. The separate online tile check is a read-only live guest page.""")
doc("RESPONSIVE_BROWSER_REPORT.md","Responsive and browser validation",f"""Browsers actually tested: {json.dumps(browser['versions'])}.

Matched Edge before/after empty states at 1920x1080, 1366x768, 768x1024, 390x844 and 360x800. Populated current/manual fixtures captured at all five viewports in both Edge and Chrome. Main cards are #FFFFFF; desktop has roughly 1:2 directory/map columns; tablet/mobile place the map before the directory; directory scrolls independently. No horizontal overflow in tested states. Mobile map dragging is opt-in and otherwise allows page scrolling.

See [after_browser.json](validation/after_browser.json), [populated_browser.json](validation/populated_browser.json) and [supplemental_results.json](validation/supplemental_results.json). Expand/Escape, focus containment, resize, selection, zoom, fit/recenter and mobile drag toggles passed.

Screenshot folders: [before](screenshots/before/), [after](screenshots/after/), [populated](screenshots/populated/). All populated shots visibly identify fictional branch/rating/GPS fixtures; automated maps use labelled local SVG test tiles. HTTPS is blocked during repeatable browser tests, so the existing remote icon font is absent from these captures. The separate [online live empty screenshot](screenshots/live_online_empty.png) shows real geographic tiles and the existing online shell icons. No user browser profile or location history is reused.

These are desktop Chromium viewport emulations, not physical-device or Safari/Firefox certification.""")
doc("LEAFLET_OPENSTREETMAP_REPORT.md","Leaflet and OpenStreetMap integration","""Leaflet 1.9.4 JS/CSS, five image assets and BSD 2-Clause license are vendored locally under static/vendor/leaflet-1.9.4/. Published JS/CSS integrity hashes were verified; see [leaflet_asset_manifest.json](leaflet_asset_manifest.json). Leaflet has no runtime CDN dependency.

Production tile URL is https://tile.openstreetmap.org/{z}/{x}/{y}.png. Attribution remains visible and linked. Normal browser User-Agent, Referer and HTTP cache behavior are preserved; there is no forced no-cache, offline download, bulk prefetch or tile proxy. Ordinary online use still needs internet and follows the provider's best-effort policy. Provider sees displayed map-area tile requests; the UI discloses this.

One fixed viewport was checked with real tiles, then the same initial viewport was rechecked for full-page paint diagnostics without map pan/zoom/GPS. All repeatable interaction tests use local labelled test tiles. [Online result](validation/online_map.json) records actual loaded tile URLs and outcomes, not mock success. The headless full-page capture showed an offscreen paint artifact; [normal viewport map capture](screenshots/live_online_map_viewport.png) confirms the geographic tiles fill the visible map. Tile failure leaves the directory usable and exposes Retry Map Tiles.

[Leaflet official reference](https://leafletjs.com/reference-1.9.4.html), [OSM tile policy](https://operations.osmfoundation.org/policies/tiles/), [verified province reference point](https://digital.library.unt.edu/explore/locations/p18791/). No paid API or cloud deployment.""")
doc("GEOLOCATION_VALIDATION_REPORT.md","Browser geolocation validation","""Exactly two modes. Default Current Location does not request permission on load. Detect, Refresh and Try Again call getCurrentPosition with enableHighAccuracy=true, timeout=15000, maximumAge=0. Pending requests are locked; stale callbacks after mode switches are ignored. Marker and accuracy circle are updated instead of duplicated. Browser-reported accuracy above 1000 m triggers a caution, not an evidence-eligibility cutoff.

Mock success, denial, timeout, unavailable, unsupported, invalid coordinates, low accuracy, pending duplicates, refresh and manual switching passed in Edge/Chrome. Native browser geolocation with granted CDP permission and virtual coordinates passed on both localhost and 127.0.0.1 in each browser. No physical GPS accuracy claim is made.

Manual mode clears the user marker, accuracy circle, GPS values, distances and radius; distance sorts are disabled and alphabetical order is selected. Returning to Current Location waits for another explicit detection. Reset preserves active mode and the current GPS or manual municipality.

[Populated browser results](validation/populated_browser.json), [supplemental results](validation/supplemental_results.json), [API reference](https://developer.mozilla.org/en-US/docs/Web/API/Geolocation/getCurrentPosition).""")
doc("MUNICIPALITY_COVERAGE_REPORT.md","Municipality coverage","""All 48 approved Pangasinan localities are loaded from MariaDB: 4 CITY and 44 MUNICIPALITY records. Identifiers match the cleaned approved scope file; every locality is available in the filter and searchable manual selector. Invalid and repeated identifiers return HTTP 400. Manual filter/selector synchronization includes restoring a locality previously hidden by search.

[All locality records](municipality_coverage.csv), [source validation](validation/source_audit.json). Locality names are scope metadata, not verified branch coordinates or inferred GPS reverse-geocoding results.""")
doc("BANK_DIRECTORY_COVERAGE_REPORT.md","Bank directory coverage","""43 original inventory entries are reconciled using the existing Bank Profile canonical directory and its approved alias handling. All 43 resolve uniquely; no duplicate dropdown identities were introduced. The database contains 49 canonical identity records; this does not assert 49 currently operating local branches. Linked canonical Bank Profile identities remain supported without changing the original inventory.

[43-entry coverage](bank_directory_coverage.csv), [source audit](validation/source_audit.json). No identity aliases or original workbooks were modified.""")
doc("BRANCH_COORDINATE_AVAILABILITY_REPORT.md","Branch coordinate availability",counts+"\n\n"+limitations+"""

The runtime reads the approved confirmed-map view, joins actual operational branches and evidence, and validates canonical bank/locality, Pangasinan scope, name/address, finite ranges, operation status, branch dates, coordinate status, release status, operation proof and coordinate proof. Unknown/incomplete/conflicting records are excluded. Multiple branches from the same bank remain separate. Complete keyset retrieval does not impose the legacy 200-row display limit.

[Missing-coordinate inventory](missing_branch_coordinate_inventory.csv) contains only candidate/bank/locality IDs, status and reasons. It is a review inventory, not a promotion or geocoding plan. No CSV/XLSX file is read by the Nearby request path.""")
doc("SEARCH_FILTER_VALIDATION_REPORT.md","Search and filter validation","""Search matches partial case-insensitive bank names, approved aliases, branch names, actual addresses and localities. Bank, locality, radius and order compose over the full eligible browser catalog; server filtering never truncates that catalog. Current-position radius uses unrounded numeric Haversine km. Manual mode has no origin or distance controls.

Nearest/farthest and A-Z/Z-A orders, radius edges, combined filters, address search, alias search, Clear, Apply, Reset and stale selection clearing passed. Empty states distinguish pending data, selected-bank missing locations, selected-area missing branches, no nearby branches and no matches. Server rejects invalid enums, repeated values, unknown IDs, control characters and oversized search. Queries use parameters.

[Distance/filter cases](validation/distance_results.json), [route checks](validation/functional_results.json), [browser interactions](validation/populated_browser.json), [supplemental checks](validation/supplemental_results.json).""")
doc("DISTANCE_CALCULATION_VALIDATION.md","Distance calculation validation","""Distances use the Haversine formula in static/js/nearby_core.js:

a = sin²((lat2-lat1)/2) + cos(lat1) cos(lat2) sin²((lon2-lon1)/2), with radians.
d = 6371 * 2 * atan2(sqrt(a), sqrt(1-a)) km; clamp a to [0,1] for floating-point stability.

Tests independently check an equatorial degree (R*pi/180), antipodal distance (R*pi), half-degree north/south, symmetry, zero, endpoints and invalid/nonfinite/boolean/string coordinates. Distances below 1 km are formatted in meters; others in km with one decimal. Sorting and radius filtering use the full numeric value, not formatted text.

Fixture GPS refresh changes the nearest branch and updates one user marker. Manual mode never calculates distances from an invented municipal center. All distances are labelled straight-line estimates, not road travel distances.

[29 actual cases](validation/distance_results.json), [browser refresh/radius checks](validation/populated_browser.json).""")
doc("MAP_DIRECTORY_SYNCHRONIZATION_REPORT.md","Map and directory synchronization","""A single filtered branch array feeds both directory cards and branch marker layers. Stable public branch IDs identify multiple branches, including numeric SQL IDs normalized to strings. Selecting a card opens its popup and highlights its marker; selecting a marker highlights and scrolls its card. Filtering away the selection clears popup/highlight. Refresh replaces the branch layer rather than appending duplicates, while preserving one user marker.

Popups use safe DOM textContent for database fields. User location uses a blue circle with white outline/accuracy circle; branches use pins; selection uses teal. Native Leaflet zoom/drag and page-specific fit/recenter/expand controls share one map. ResizeObserver invalidates map size after panel changes. Tile errors expose retry without erasing branches.

[Browser cases](validation/populated_browser.json), [supplemental controls](validation/supplemental_results.json), [SQL coverage](validation/sql_integration.json).""")
doc("BANK_SATISFACTION_INTEGRATION_REPORT.md","Bank satisfaction integration","""Nearby reuses bank_profile_data.research and the existing module_data.satisfaction reader. Only eligible overall satisfaction measurements are exposed, with their actual scale, valid observation count and bank-level label. No branch-specific rating is inferred. No synthetic response/review tables, onboarding scores or recommendation percentages are used as satisfaction.

Actual runtime research remains unavailable, so N/A is shown. Isolated in-memory contract fixtures check a fictional 4.5/5, N=25 value and exclude DEMO ONLY material. These fixtures are not published research or persisted live. [Functional cases](validation/functional_results.json), [populated screenshots](screenshots/populated/), [SQL N/A check](validation/sql_integration.json).""")
doc("DIRECTIONS_VALIDATION_REPORT.md","Google Maps Directions validation","""Get Directions generates https://www.google.com/maps/dir/?api=1&destination=latitude%2Clongitude for the selected eligible branch. No user origin, API key, routing request or registered address is added. Links open a new tab with noopener noreferrer. Invalid coordinates yield no directions URL in the helper and cannot pass branch release eligibility.

The destination/encoding and per-branch link behavior passed Node, route and browser checks. External Google routing and actual travel time were not measured. [Actual helper checks](validation/distance_results.json), [browser checks](validation/populated_browser.json), [official Google Maps URL documentation](https://developers.google.com/maps/documentation/urls/get-started).""")
doc("BANK_PROFILE_INTEGRATION_REPORT.md","Bank Profile integration","""Each branch card/popup links to /bank-profile?bank=canonical_id. Existing bank-wide View on Map links still open the selected bank. The only Bank Profile source edit adds branch=branch.branch_id to the existing per-branch map link; no profile layout, styling or data source was redesigned.

Nearby checks that a branch deep link is eligible and belongs to the selected bank/locality; mismatches/unknowns return HTTP 400. Numeric database IDs work across the reverse link. Route integration and actual SQL deep links passed. Integrity checks prove the profile partial equals its backup after exactly this one link substitution.

[Functional checks](validation/functional_results.json), [real SQL checks](validation/sql_integration.json), [integrity](validation/integrity_after.json).""")
doc("LOCATION_PRIVACY_SECURITY_REPORT.md","Location privacy and security","""Precise user coordinates exist only in the client closure. Detection is explicit and one-time; there is no watchPosition, location history, localStorage, sessionStorage, account write, application query parameter, analytics event, console location log or server-side GPS submission. Manual mode/page exit clear in-memory position. The registered profile address is never read by Nearby.

The online map provider receives normal area-based tile requests; Google receives branch destination only when its link is chosen. The page discloses internet and map-area privacy implications. This is not a claim that external providers see no network metadata.

Input and canonical relationship validation, parameterized SQL, autoescaped SSR, JSON script escaping, DOM textContent, missing-rating guards and generic database failure handling passed tests. Error details/credentials are not rendered. Test browser profiles are temporary and removed; report data contains only mock GPS fixtures and aggregate integrity hashes/counts, no private accounts or protected backup contents.

[Functional security checks](validation/functional_results.json), [supplemental runtime storage checks](validation/supplemental_results.json), [browser error checks](validation/populated_browser.json).""")
doc("HEADER_SIDEBAR_PRESERVATION_REPORT.md","Header and sidebar preservation","""The shared header/sidebar templates, styles and scripts retain their exact baseline hashes. All original Dashboard, Comparison, Analytics, Recommendations and authentication/onboarding sources outside the five authorized edited files are unchanged. The only header-rendered difference is the explicitly requested Nearby page description, supplied as route context; no shared header markup was edited.

Ten matched viewport/mode states each compare header and sidebar DOM/styles/geometry. All 20 comparisons pass; measured interior screenshots are pixel-identical in these matched offline captures (maximum channel difference zero). The required title/description region is excluded from the header control pixel crop. Reported source integrity remains the primary preservation evidence.

[Exact checks](validation/integrity_after.json), [DOM and pixel details](validation/header_sidebar_preservation.json).""")
doc("DATABASE_DATASET_INTEGRITY_REPORT.md","Database and dataset integrity","""The original baseline and protected DPAPI backup were retained, not regenerated. Backup SHA-256 and decryption verification passed in the user context. Final live consistent-read fingerprints match every original table/view, normalized schema and record aggregate. No table, view, live record or schema was added/removed/changed.

Current preserved counts: users=7; user_preferences=2; sb_saved_banks=2; sb_saved_comparisons=0. Demo response/review collections remain 150/130 and are never a Nearby data source. All original datasets, bank logos, review archives and Phase 9 evidence files are byte-identical.

One pre-existing Recommendations server log received appended runtime output during the interrupted session. Its entire original byte prefix matches the baseline hash. The append is documented separately, not silently ignored or truncated. No historical report was rewritten.

[Final hashes/counts](validation/integrity_after.json), [original baseline](integrity_baseline.json), [append-only exception](validation/runtime_log_exceptions.json), [source audit](validation/source_audit.json). These are aggregate hashes and metadata, not database dumps.""")
doc("ROLLBACK_INSTRUCTIONS.md","Rollback instructions","""No live schema/data migration was made; rollback requires application files only.

1. Stop the local Nearby launcher after verifying its exact script path/port.
2. In the original Windows user context, load scripts/snapshot_nearby.py and call snapshot.unpack(). This verifies the protected backup SHA-256 and decrypts it; do not print or export its SQL/private contents.
3. Restore only the five paths marked modified in modified_file_inventory.csv from the backup's application mapping (base64 decode). Do not restore unrelated previously completed modules or database SQL.
4. Remove only the twelve added application paths listed in the inventory after confirming each resolved path remains inside New_Satisbank. The vendor directory is new to this enhancement. Retain this report directory, baseline and protected backup for audit.
5. Restart app.py or the chosen local launcher. Run preserved encoding/regression checks in disposable restores and verify live DB/dataset fingerprints against integrity_baseline.json.

Never overwrite the current database with the pre-enhancement SQL: it is unnecessary and could erase legitimate later additions. Do not delete .local-backups or expose the DPAPI payload. If rollback occurs after unrelated application changes, merge the five file restorations carefully instead of replacing subsequent work.""")
doc("LOCAL_VALIDATION_GUIDE.md","Local startup and validation","""From New_Satisbank, with the existing XAMPP MariaDB service running and existing protected local configuration:

- Start the application: python database/enhancements/nearby_banks_redesign/scripts/serve_nearby.py --port 5000
- Open http://localhost:5000/login, use guest/sign in, then open /nearby-banks.
- Detect My Location requires browser permission; manual city selection requires none.
- Normal geographic tiles/directions need internet; Leaflet assets are local.
- No paid credentials, cloud deployment or new database schema is required.

Reproducible validation commands (Python uses existing Flask/MySQL dependencies; browser harness additionally uses websocket-client, BeautifulSoup4 and Pillow; Node is needed for the pure JS checks):
python database/enhancements/nearby_banks_redesign/scripts/run_functional.py
python database/enhancements/nearby_banks_redesign/scripts/run_populated.py
python database/enhancements/nearby_banks_redesign/scripts/sql_integration.py
python database/enhancements/nearby_banks_redesign/scripts/run_regressions.py
python -m unittest test_template_encoding -v
python database/enhancements/nearby_banks_redesign/scripts/verify_integrity.py

Use run_nearby.py after only when recapturing responsive evidence is warranted. **Do not run snapshot_nearby.py capture again or overwrite the before evidence.** The original backup is user-scoped DPAPI; run isolated tests in that Windows context. The optional online_map_check.py is a single initial-view diagnostic, not a sweep or load test. Supplemental checks expect the existing local 5000/5001 launchers; adjust only their test target ports if intentionally using another port.

Test scripts that mutate records guard a unique satisbank_rp_test_ database and drop it in finally. No isolated fixture server is a production feature.""")
doc("NEARBY_BANKS_REDESIGN_REPORT.md","SatisBank 2.0 Nearby Banks redesign and functional map integration",f"""Implementation and validation complete within the authorized scope. Bookmarks enhancement and further Phase 9 work were not started. Approval is required before moving beyond this enhancement.

## Resume outcome

The existing correct implementation, protected backup and before captures were preserved. See [implementation progress](IMPLEMENTATION_PROGRESS.md) for recovered work and resolved defects. Real numeric SQL branch IDs and search-hidden municipality synchronization were repaired during continuation.

## All 17 requirements

{reqtable}

## Live data and limitations

{counts}

{limitations}

## Design and interaction

Pure white #FFFFFF main and branch cards, soft raised/inner shadows, rounded 16px cards and 10-12px controls. Scoped palette: royal blue #0052CC, slate #102442 and #556984, teal #0F766E, canvas #F4F6FA. Existing Dashboard/Bank Profile hierarchy, button treatment, logos and spacing informed the UI. Shared header/sidebar remain unchanged apart from the required route-supplied page purpose text.

Location selector precedes search/filter card; desktop directory/map use approximately 1:2 columns; tablet/mobile show the map above the directory. Directory has independent scrolling. Manual mode disables GPS distances/radii/nearest sorts, clears user marker/accuracy and uses actual eligible locality branches only. Reset preserves active origin/mode; refresh changes the origin only after another explicit browser request.

Leaflet is locally pinned and integrity-verified; online OSM tiles have attribution. Fit, recenter, zoom, expand/collapse, map resize, bidirectional marker/card selection and tile retry are implemented. Directions use a destination-only Google Maps URL; Bank Profile links retain canonical identity and branch relationships. GPS is temporary in-memory browser data; the profile address is not used.

## Actual validation

{table}

42 matching/fixture/online screenshots are listed in the screenshot inventory. [Before](screenshots/before/), [after](screenshots/after/), [populated](screenshots/populated/) and [online live empty state](screenshots/live_online_empty.png). Fixture screenshots are visibly labelled and do not represent verified banking facts. Desktop Chrome/Edge viewport emulation passed at all five specified sizes. Physical mobile hardware and GPS accuracy remain unverified.

## Modified application files

Five existing application files changed and twelve paths were added (including Leaflet license/images). Documentation/test scripts are additional files under this enhancement directory. Exact path, byte count and before/after SHA-256 appear in [inventory](modified_file_inventory.csv).

{filetable}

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

All required deliverable categories are mapped in [DELIVERABLES_INDEX.md](DELIVERABLES_INDEX.md). No application issue remains unresolved in the tested scope; verified branch data, eligible research, physical accuracy and external service availability remain explicit limitations.""")
# File inventory covers documentation, tests, source references, screenshots and validation artifacts.
shots=sorted((OUT/"screenshots").rglob("*.png"))
with (OUT/"screenshot_inventory.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.writer(f);w.writerow(["relative_path","bytes","kind"])
    for p in shots:w.writerow([p.relative_to(OUT).as_posix(),p.stat().st_size,"fictional isolated fixture" if "populated" in p.parts else "live data empty state" if "after" in p.parts or "live_online" in p.name else "historical before"])
doc("DELIVERABLES_INDEX.md","Required deliverables index","""1. Final report: NEARBY_BANKS_REDESIGN_REPORT.md.
2-4. Actual HTML/CSS/JS live paths: SOURCE_FILE_REFERENCES.md and modified_file_inventory.csv.
5-12. Matched before/after, desktop/tablet/mobile, current/manual, live empty and labelled populated states: screenshots/ and screenshot_inventory.csv.
13. LEAFLET_OPENSTREETMAP_REPORT.md.
14. GEOLOCATION_VALIDATION_REPORT.md.
15. MUNICIPALITY_COVERAGE_REPORT.md and municipality_coverage.csv.
16. BANK_DIRECTORY_COVERAGE_REPORT.md and bank_directory_coverage.csv.
17. BRANCH_COORDINATE_AVAILABILITY_REPORT.md.
18. missing_branch_coordinate_inventory.csv.
19. SEARCH_FILTER_VALIDATION_REPORT.md.
20. DISTANCE_CALCULATION_VALIDATION.md.
21. MAP_DIRECTORY_SYNCHRONIZATION_REPORT.md.
22. BANK_SATISFACTION_INTEGRATION_REPORT.md.
23. DIRECTIONS_VALIDATION_REPORT.md.
24. BANK_PROFILE_INTEGRATION_REPORT.md.
25. LOCATION_PRIVACY_SECURITY_REPORT.md.
26. modified_file_inventory.csv.
27. FUNCTIONAL_TEST_REPORT.md and actual validation/*.json / regression_output.txt.
28. RESPONSIVE_BROWSER_REPORT.md and actual browser JSON/screenshots.
29. HEADER_SIDEBAR_PRESERVATION_REPORT.md and validation/header_sidebar_preservation.json.
30. DATABASE_DATASET_INTEGRITY_REPORT.md, integrity_baseline.json, validation/integrity_after.json and runtime_log_exceptions.json.
31. ROLLBACK_INSTRUCTIONS.md.

Additional: IMPLEMENTATION_PROGRESS.md, LOCAL_VALIDATION_GUIDE.md, source audit hashes, Leaflet asset manifest and executable validation scripts. Protected database backup remains outside this documentation directory under .local-backups/nearby_banks_redesign/; no dump, password, session secret or private user record is exported.""")
print("Documentation complete;",len(inventory),"application paths;",len(shots),"screenshots")
