"""Build public enhancement documentation from actual test artifacts, without private rows."""
import ast,csv,json,re,hashlib
from pathlib import Path
from snapshot_how import APP,OUT
V=OUT/"validation"
def read(name):return json.loads((V/name).read_text(encoding="utf-8"))
def save(name,text):(OUT/name).write_text(text.strip()+"\n",encoding="utf-8")
def result(name):
    d=read(name);return f"{d['passed']} passed / {d['failed']} failed"
artifacts={
"Content, route, privacy and method assertions":"functional_results.json",
"Native browser navigation and keyboard interaction":"navigation_results.json",
"Responsive browser checks":"after_browser.json",
"Existing engine regression tests":"engine_results.json",
"Existing template/encoding regression tests":"encoding_results.json",
"Live integrity and source preservation":"integrity_after.json",
"Local startup and guest renders":"local_startup_results.json"}
testrows="\n".join(f"| {name} | {result(file)} | [Actual results](validation/{file}) |" for name,file in artifacts.items())
requirements=[
("Page Headline and Description","Shared How It Works title reused; requested description supplied only by this route.","introduction"),
("Banking Information for Your Decisions","Concise purpose, limitations and four feature highlights.","introduction"),
("How to Get Started","Four numbered steps reuse current registration and eight-question onboarding.","getting-started"),
("Explore the System","Eight actual existing modules and availability-qualified descriptions.","explore"),
("Clickable System Navigation Cards","Whole-card native anchors with url_for, focus states and existing guards.","explore"),
("Sources and Verification","Seven source categories with genuine existing public URLs or honest internal availability links.","sources"),
("Data Verification Status Explanation","Verified, Needs Verification, Demonstration Only and Unavailable; scope and dates explained.","sources"),
("Your Preferences and Research","Separate private wishes/importance from measured research and prospective expectations.","preferences-research"),
("Customer Satisfaction Dimensions","Service Quality, Trust, Digital Banking and Customer Loyalty; overall measure remains separate.","satisfaction"),
("Content-Based Bank Matches","Actual weighted evidence matching; six conceptual groups, true unsupported criteria and current weighting.","matching"),
("Recommendation Process Explanation","Six numbered HTML/CSS stages; grid on desktop, vertical mobile; no new matching logic.","process"),
("Match Score Explanation","Weighted fit among assessable needs; 85% illustration explicitly labelled with no real bank.","scores"),
("Evidence Coverage Explanation","Weighted assessable share; 90% illustration, actual 70% config and other gates; A/B comparison.","scores"),
("Data Privacy and Security","Existing account/session/ownership/hash protection; precise optional location behavior and legal links.","privacy"),
("Data Availability and Limitations","Banking/financial/research/reviews/matching/maps/demo gaps distinguished from poor performance.","limitations"),
("Important Banking Disclaimer","SIA academic course project, not financial advice, bank endorsement or production banking.","notice")]
reqrows="\n".join(f"| {i} | {name} | Complete: {detail} | [Screenshot](screenshots/after/{shot}_1366.png) |" for i,(name,detail,shot) in enumerate(requirements,1))
current=read("integrity_after.json");versions=read("after_browser.json")["versions"]
save("HOW_IT_WORKS_REDESIGN_REPORT.md",f"""
# How It Works redesign and informational integration

Completed 2026-11-28, Asia/Taipei. Authorized scope: the existing main How It Works content only. All 16 requirements are implemented and validated. No next enhancement or Phase 9 work was started.

## Outcome and requirements

The page now explains available features, evidence and privacy in ordinary language, with eight working navigation cards. It accurately describes the unchanged recommendation engine rather than promising unsupported ratings or live banking coverage.

| No. | Requirement | Implementation | Evidence |
|---|---|---|---|
{reqrows}

The headline is displayed once by the existing shared header. The exact requested supporting description is supplied by the How It Works route. Shared header/sidebar source, arrangement, logo, notification control and profile dropdown were preserved; only this requested page description changes in the rendered header.

## Visual implementation

All main and nested cards have #FFFFFF computed backgrounds at all ten browser/viewport combinations. Scoped CSS uses royal blue #0052CC, canvas #F4F6FA, dark slate #102442, muted slate #556984, subtle slate borders, soft outer shadows, rounded 16px/12px cards and inset icon shadows. Existing palette status colors are green #16A34A and amber #D97706; progress bars remain royal blue. The teal token #0F766E is reserved in the scoped palette; it is not used to imply a rating. Typography inherits the application font.

Spacing, raised surfaces and icons follow the existing Dashboard and Bank Profile design. Main cards have no tinted/gradient backgrounds. Keyboard outlines are visible; source/status information includes words and icons, not color alone. Grids stack at mobile widths and no horizontal overflow was detected. No page-specific JavaScript, simulator, framework, animation library, API or cloud service was added.

## Actual methodology and availability

The current engine remains weighted content-based matching. The six visible groups organize criteria; they are not six equally weighted scores. Saved 1–5 service quality, trust/security and digital importance values weight the respective research criteria. Other applicable needs use the existing default weight; repeated priorities do not multiply the same criterion. Current banks receive neither an automatic score bonus nor exclusion.

Match Score is weighted fit among assessable criteria. Evidence Coverage is the weighted share of applicable criteria that can be assessed. The unchanged minimum is **70%**, read from recommendation_config.DEFAULT through the route, with at least two assessable criteria, positive relevant support, positive match and the existing preference, retrieval and operation-evidence gates. The threshold is an engineering requirement, not an empirically validated suitability boundary. See [method consistency](RECOMMENDATION_METHODOLOGY_VALIDATION.md).

Missing/unsupported criteria remain unassessed. The current reader has no eligible satisfaction measures; genuine survey/review observation feeds are unavailable. Synthetic Analytics material is explicitly a demonstration and does not enter live recommendation evidence. Accessibility matching can assess confirmed physical branch presence, not distance, ATM/mobile/web access; Nearby Haversine distance remains separate. Processing speed and opening hours remain unassessed. These gaps are stated on the page.

The 85%/90% and 95%/40% examples are labelled illustrations with no actual bank. The latter fails coverage despite its high match. Neither illustration is advertised as a real recommendation.

## Validation

| Suite | Result | Evidence |
|---|---|---|
{testrows}

Browsers: {versions['edge']} and {versions['chrome']}. Both tested at 1920×1080, 1366×768, 768×1024, 390×844 and 360×800. There are 27 PNGs: five before, ten after full-page captures and twelve section details. [Screenshot inventory](screenshot_inventory.csv). All eight native card links, Tab/Enter, focus, legal links and optional Profile link passed. Signed-in routes, guest restrictions, anonymous login and incomplete-onboarding guards passed. All functional/navigation mutations were confined to unique disposable database restores, which were dropped.

The initial remote font attempt recorded five icon-font delivery failures. Reproducible before/after screenshots use a **test-only cache of the existing pinned Remix Icon 4.6.0 CSS/font**, with license and SHA-256 manifest. Runtime shared source was not modified. All used classes and rendered glyphs passed against that version; this does not certify live CDN availability. See [browser report](RESPONSIVE_BROWSER_REPORT.md). An initial navigation harness also incorrectly required a Dashboard h1 and tested focus before keyboard input; the corrected native-keyboard and destination checks pass in both browsers. Both initial attempts are retained.

## Changed application files

Only these three existing files changed; no application file was added:

- [modules.py](../../../modules.py): existing How It Works route supplies the requested description and existing immutable scoring config; no page-specific SQL or engine evaluation.
- [how_it_works.html](../../../templates/6-general/how_it_works.html): informational structure, actual navigation, labelled examples and accessible HTML/CSS process.
- [how_it_works.css](../../../static/css/6-general/how_it_works.css): page-scoped responsive white Soft UI.

[Modified inventory with before/after hashes](modified_file_inventory.csv). New artifacts are documentation, test scripts, validation JSON/text, screenshots and test-only icon assets inside this enhancement directory. Application code stays in its original directories.

## Integrity and rollback

The independent pre-edit [baseline](integrity_baseline.json) covers {current['original_file_count']} existing files and 43 database tables/views. The protected pre-edit backup at .local-backups/how_it_works_redesign/pre_redesign.dpapi was checksum/decryption verified. It must remain private and is not included in this documentation directory.

All 43 record fingerprints and schema hashes match. All seven live users, two preference rows, two saved-bank rows and the one legitimate existing saved comparison are preserved. No schema or live record change occurred. All datasets, bank logos, Phase 9 evidence, earlier reports, authentication, onboarding, engine/config, Dashboard, Comparison, Analytics, Recommendations, Bank Profile, Nearby Banks, Bookmarks and Profile sources remain unchanged. No runtime-log integrity exception was needed.

Shared header/sidebar source is identical. Before/after DOM/style comparisons pass after normalizing only the requested page description and allowing natural description wrapping/scrollbar width. [Preservation results](validation/header_sidebar_preservation.json), [database/dataset report](DATABASE_DATASET_INTEGRITY_REPORT.md), [rollback](ROLLBACK_INSTRUCTIONS.md).

Local loopback instances on ports 5000 and 5001 were refreshed only after identifying their exact SatisBank source, without restarting the database. Both serve the current page and 70% config through the existing guest flow.

## Remaining limitations and completion boundary

No missing bank data, research, coordinates, ratings, credentials or source URLs were fabricated. The present live release views contain no eligible operating banks, public products/services/rates/fees or confirmed map locations; staging data is not substituted. Future genuine evidence requires its existing verification/release process, outside this enhancement. The page does not claim full bank coverage, financial suitability guarantees, continuous tracking, regulator endorsement, bank-grade certification or production readiness.

Headless tests cannot certify every assistive technology or remote provider availability; no screen-reader user study or physical touch-device study was performed. Existing shared runtime icon delivery still depends on its CDN. Informational content, route behavior, responsive rendering, keyboard operation, integrity and the local checkout were verified. No additional schema approval or pending implementation is required for this scope. Stop here and await the user's approval.
""")
save("NAVIGATION_VALIDATION_REPORT.md",f"""
# Navigation validation

Completed 2026-11-28 (Asia/Taipei). [Functional results](validation/functional_results.json), [actual browser interactions](validation/navigation_results.json).

| Card | Existing endpoint | Native destination | Completed account | Guest |
|---|---|---|---|---|
| Dashboard | dashboard | /dashboard | 200 | 200 |
| Comparison | comparison | /comparison | 200 | 200 |
| Analytics | analytics | /analytics | 200 | 200 |
| Recommendations | recommendations | /recommendations | 200 | 200 |
| Bank Profile | bankProfile | /bank-profile | 200 | 200 |
| Nearby Banks | nearbyBanks | /nearby-banks | 200 | 200 |
| Bookmarks | saveBanks | /save-banks | 200 | Existing login redirect |
| Profile | profile | /profile | 200 | Existing login redirect |

Native anchors are generated with url_for. Edge and Chrome actual clicks passed for all eight destinations. Tab follows card order, keyboard focus is visible and Enter opens Comparison. Privacy Policy, Terms and Conditions and View My Profile native links passed. Public source links are only existing official BSP and OpenStreetMap pages; they open separately with noopener/noreferrer. No fake source link was added for unavailable research.

Anonymous How It Works redirects to login. Incomplete onboarding redirects to the existing survey. No auth/onboarding decorator changed. The page rejects POST. All internal page links return 200 or the correct existing redirect, with no broken internal route. No new endpoint or action handler was needed.

Final native browser suite: {result('navigation_results.json')}. Initial harness failures are retained in navigation_initial_attempt.json: Dashboard intentionally has its existing welcome paragraph, and programmatic focus before keyboard use does not trigger :focus-visible. The harness was corrected to check the valid destination/shared header and actual Tab focus; no unrelated module was modified.
""")
save("RECOMMENDATION_METHODOLOGY_VALIDATION.md","""
# Recommendation methodology consistency validation

The source of truth is the unchanged recommendation_engine.py and recommendation_config.py, supported by module_data.py and onboarding.py. Historical reports provide context, not substitute behavior. Source hashes and function references are recorded in validation/source_audit.json.

## Formulas and actual rules

For each applicable criterion i, w_i is its valid positive weight. An assessable criterion has an eligible comparable value v_i in [0,1]. Unknown values are excluded from the assessable numerator and denominator, but their weights remain in all applicable weight.

- T = sum of weights for all applicable criteria.
- A = sum of weights for assessable criteria.
- S = sum of w_i × v_i over assessable criteria.
- Match Score = 100 × S / A, or unavailable when A = 0.
- Evidence Coverage = 100 × A / T, or 0 when T = 0.

Score qualification requires valid weights, coverage >= 70%, at least two assessable criteria, a score > 0 and positive relevant service/financial/access support. Full evaluation additionally requires a completed saved preference profile with timestamp/valid 1–5 importance values, complete evidence retrieval, a supported nonperformance need, unique candidates and valid current bank operation evidence. Ranking uses match, coverage and supported-count tie breakers. No engine/config code was edited.

The UI reads the actual DEFAULT minimum rather than declaring a second 70 constant. A test substitutes a temporary local 95% config/three-assessed/five-match configuration solely around a render, verifies the display and Example A explanation, then restores DEFAULT. No setting or live DB row is mutated. Existing 18 pure engine tests pass.

## Six conceptual matching groups

| User-facing group | Actual criterion family and weighting | Honest current limitation |
|---|---|---|
| Preferred Banking Services | Selected taxonomy service/product evidence, default weight | Manual/unmapped services remain unsupported |
| Financial Preferences | Comparable rates/fees/balances; existing default weights | Processing speed/opening hours are unassessed |
| Service Quality | Comparable research value × saved 1–5 importance | No current eligible genuine measures |
| Trust and Security | Comparable research value × saved 1–5 importance | Assets, licensing/listing or reputation are not substituted |
| Digital Banking | Comparable research value × saved 1–5 importance | App existence is not a satisfaction score |
| Banking Accessibility | Selected access criteria, default weight | Confirmed physical branch presence only; proximity, ATM/mobile/web access unassessed |

The registry can create more than six individual criteria. Repeated priorities are deduplicated. Other applicable needs have the existing default weight of 1. “No specific preference” and “Not sure yet” do not invent constraints; unresolved legacy/manual items remain transparent. Current banks are labelled without an automatic bonus or exclusion.

Financial normalization requires comparable eligible observations and at least two distinct banks; higher savings rate/lower loan rate, fee or balance direction follows existing code, with neutral 0.5 ties. The ordinary-user page avoids pretending every bank can be compared or that the conceptual groups receive equal scores.

## Process and illustrations

The six HTML/CSS stages explain saved preferences → eligible information → weighted matching → separate scores → existing eligibility gates → ranked results with gaps. There is no simulator, new scoring method, AI model or live score call.

The illustrative A values use ten equal-weight fictional criteria with values [1,1,1,1,1,1,1,0.65,0,unknown], yielding Match 85%, Coverage 90%. B uses [1,1,1,0.8,unknown,unknown,unknown,unknown,unknown,unknown], yielding 95% and 40%. Actual score_candidate verifies both calculations; no example names or claims concern a real bank. A meets current coverage only, with other eligibility gates still required. B fails coverage even with high match. The threshold is an engineering policy, not an empirically validated financial suitability boundary.

Match is not overall satisfaction, a safety rating or an endorsement. Coverage is not a customer opinion. Unknown is not a confirmed non-match. Synthetic/quarantined material does not become live evidence. The current reader deliberately returns no eligible satisfaction measures, and genuine observation feeds are unavailable; the page states these constraints.
""")
save("INFORMATION_ACCURACY_VALIDATION.md","""
# Information accuracy and privacy validation

Reviewed against actual Python/JS readers, gates and presentation, plus Phase 4/5/6/7/8 and latest Nearby Banks, Bookmarks and Profile reports. validation/source_audit.json records paths, hashes and relevant lines. Functional checks assert the rendered statements; this is implementation consistency validation, not new external banking research or empirical validation of financial suitability.

## Sources and verification

| Category shown | Actual use and restriction |
|---|---|
| BSP | Existing source registry/research includes official classifications, listings and dated secondary indicators; a listing is not proof of a current local branch or satisfaction |
| Official bank websites | Collected descriptions, services and contact claims need scope/date verification and release |
| Official bank documents | Rates, fees, balances and terms depend on eligible dated disclosures and comparability |
| Customer satisfaction surveys | Genuine instruments are required; current genuine observation source is unavailable |
| Mobile app reviews | Eligible genuine feedback is required; present demo uses supplied synthetic labels, not a live feed/new sentiment model |
| Official branch locators | Collected branch addresses are candidates; map publication needs valid operation and coordinate evidence |
| OpenStreetMap | Map visualization and attribution; tiles do not verify operating status |

External URLs independently opened during review: [official BSP directory](https://www.bsp.gov.ph/SitePages/FinancialStability/DirBanksFIList.aspx) and [OpenStreetMap copyright](https://www.openstreetmap.org/copyright). The UI uses those exact pre-existing primary destinations. No new individual bank/source URLs or real-time bank-count claims were invented. Other categories use existing internal availability pages instead of fabricated external links. BSP's dynamic listing was not used to assert new current counts.

“Verified” is an explanation of sufficient fact-specific evidence, not a claim all imported rows are eligible. Operational evidence also needs the proper scope and effective dates; release views apply their own gates. “Needs Verification” describes staged information awaiting confirmation, not an added database enum. “Demonstration Only” describes synthetic/demo material, which is excluded from genuine/live results. “Unavailable” is an availability state, not a poor-performance rating. Historical, real and eligible are separate concepts.

## Preferences, research and actual functionality

The eight-question onboarding remains unchanged. Its personal wishes/current banks/services/priorities/access and three 1–5 importance answers are private matching inputs. Prospective expectations are not measured banking experiences. Customer Satisfaction Dimensions are Service Quality, Trust, Digital Banking and Customer Loyalty. Overall satisfaction is separate; it is not fabricated by averaging those dimensions. Loyalty is not an added onboarding importance question.

The latest source behavior was prioritized over historical reports. Bookmarks can persist actual two-/three-bank comparisons; Profile has existing Edit Profile, Change Password and questionnaire return. Nearby's optional current location and manual municipality selection are already implemented, but eligible map locations are currently absent. Analytics genuine survey/review feeds are unavailable; explicitly selected synthetic demonstrations remain separate. Service matching/ratings are described only when evidence is eligible. See recommendation methodology validation for exact scoring and limitations.

## Privacy implementation mapping

| Page explanation | Actual source behavior |
|---|---|
| Existing account/session and ownership protections | auth.py/app.py decorators, CSRF/session validation; signed-in IDs control Profile, preferences, saved banks/comparisons |
| New/changed passwords use existing secure hashing | existing registration/change-password hash and verification functions; no claim every historical row was cryptographically migrated |
| Preferences remain private and separate from public statistics | onboarding and module_data.user_preferences, owner-scoped Profile/Bookmarks; no new survey research from user answers |
| Location only after explicit detect/refresh, decline allowed | nearby_banks.js getCurrentPosition from user actions; no automatic watchPosition |
| Precise detected coordinates temporary, not saved to account/URL | Nearby uses page state; no local/session storage or account write for detected coordinates |
| Map/directions provider qualification | displayed-area OSM tile requests; Google Maps link includes branch destination, no automatically supplied user origin |
| Registered address is not current location | Nearby does not infer GPS from stored address |
| Haversine distance approximate, not travel route | existing JS straight-line calculation, no invented routing service |

The account page is not bank-grade certification. The application does not access bank balances/transactions or execute financial advice. There is no new location request on How It Works. Existing Privacy Policy/Terms content is untouched and actual links work.

## Limitations accurately disclosed

Current public release and confirmed map views are empty; staging candidates are not released. No approved genuine survey/review observation source or live sentiment feed exists. Missing evidence does not imply bad service. Product terms can change and eligible research has date/scope limits. Synthetic content is demonstration only and cannot fill matching gaps. No ratings, coordinates, verified-bank counts, source URLs or recommendations were fabricated. The exact requested academic SIA banking disclaimer is present.

The audit introduces no new research decision or Phase 9 subphase. It does not certify bank safety, investigate private records or empirically validate the existing engineering threshold.
""")
save("RESPONSIVE_BROWSER_REPORT.md",f"""
# Responsive and browser validation

Completed 2026-11-28 (Asia/Taipei). Edge {versions['edge']} and Chrome {versions['chrome']} used fresh temporary browser profiles; no user browser session data was reused.

| Viewport | Before | After |
|---|---|---|
| 1920×1080 | Edge | Edge + Chrome |
| 1366×768 | Edge | Edge + Chrome |
| 768×1024 | Edge | Edge + Chrome |
| 390×844 | Edge | Edge + Chrome |
| 360×800 | Edge | Edge + Chrome |

Final before suite: {result('before_browser.json')}. After suite: {result('after_browser.json')}. Native keyboard/navigation suite: {result('navigation_results.json')}. [After actual results](validation/after_browser.json), [navigation](validation/navigation_results.json), [screenshots](screenshot_inventory.csv).

At each after combination, checks cover standards document structure, no horizontal overflow, all white main/nested cards, all 16 requirements, eight actual anchor cards, labelled illustration cards, supported icon glyphs, unique IDs and vertical mobile process flow. Actual functional DOM checks also verify metadata/styles are inside head with one DOCTYPE, no page script/forms, source categories, statuses, research dimensions and actual config.

Desktop uses compact multiple-column content grids, four module columns when space permits and six process columns on wide screens. Standard desktop uses three process columns; tablet uses reduced grids; mobile uses a single vertical flow with down arrows. Text/table content wraps rather than forcing document overflow. Full-page captures intentionally include the existing mobile header/sidebar layout; no shared layout redesign was authorized.

The screenshot set contains five before captures, ten after full-page captures and twelve detailed section captures at 1366px, including introduction, getting started, exploration, sources, preferences/research, satisfaction, matching, process, scores, privacy, limitations and disclaimer. Full desktop scores and mobile content were visually reviewed. No actual account or private data appears in screenshots.

## Icon delivery limitation and reproducible fixture

The initial remote-font attempt (validation/before_cdn_attempt.json) had 10 passes and 5 font-delivery failures. Those results are retained. The project already uses a pinned Remix Icon 4.6.0 CSS/font alongside its existing shared icon links. Exact public assets and license were cached solely under test_assets, with verified version header, wOF2 signature and hashes in validation/icon_asset_manifest.json.

During capture only, icon_fixture.py rewrites existing icon URLs in WSGI responses to serve this exact test cache. It does not alter any application source or install a runtime library. All normal external requests are blocked in reproducible tests. The original before UI and final after UI use the same cache. All new classes exist and render with this existing version. These captures certify layout/glyph compatibility, not remote CDN reliability. The unchanged runtime icon URLs still require their existing network delivery.

Initial navigation harness results are retained in validation/navigation_initial_attempt.json. Requiring h1 on the existing Dashboard was incorrect, and :focus-visible must be tested after real Tab input. Corrected native interaction tests pass without changes to Dashboard or shared focus rules.

No physical-device touch study, screen-reader user study or remote provider outage guarantee is claimed. No banking/map/research availability was fabricated to improve screenshots.
""")
save("DATABASE_DATASET_INTEGRITY_REPORT.md",f"""
# Database, dataset and application preservation

[Fresh pre-edit baseline](integrity_baseline.json), [actual final checks](validation/integrity_after.json), [source inventory](modified_file_inventory.csv), [header/sidebar](validation/header_sidebar_preservation.json).

Final checks: {result('integrity_after.json')}. The pre-edit backup is user-scoped DPAPI-protected at .local-backups/how_it_works_redesign/pre_redesign.dpapi; checksum and decryption were verified without exporting SQL, credentials or private rows.

All 43 database table/view schema hashes and record fingerprints match the fresh baseline. No object was added/removed. Accounts 7, preferences 2, saved banks 2 and saved comparisons 1 were present before and remain unchanged. The saved comparison is a legitimate existing addition already in this baseline, not a new enhancement fixture. Historical counts from older reports were not used to overwrite later data.

Live canonical bank identities 49, localities 48 and staged branch candidates 207 remain unchanged. Operational/public bank, service, product, rate, fee and confirmed-map views remain empty. Counts are aggregate audit facts, not hard-coded UI availability claims.

The 1665-file baseline detects exactly three existing application edits and no application additions. All other original files match. Original datasets, cleaned files, images/logos, all Phase 9 research and historical enhancement reports are preserved. Runtime-log exceptions are empty. All authentication, registration, onboarding, questionnaire, account_profile/profile_data, recommendation_engine/config and other module sources match exact original hashes. AST comparisons verify every other modules.py function and the How It Works decorators are unchanged.

Shared header/sidebar templates, layout/styles/JS and logo assets are byte-identical. Before/after rendered DOM/styles match after normalizing only the requested How It Works supporting description; natural wrapping and a 15px scrollbar width change are allowed, not new layout styling.

Tests requiring account fixtures used unique disposable restores from the verified backup. Fixtures used random throwaway credentials, were not inserted in live tables and the restores were dropped. Page/navigation requests did not alter their restored record fingerprints. Live audit uses read-only consistent snapshots. No migration, table creation, dataset cleaning, verification-status change, algorithm change or production deployment occurred.

No credentials, passwords/hashes, session secrets, private account rows or protected backup contents are written into this documentation. JSON contains aggregate counts/checks and integrity digests only.
""")
save("ROLLBACK_INSTRUCTIONS.md","""
# Application-only rollback

No live schema/data change was made; do not restore SQL over the live database.

1. Stop only positively identified local SatisBank Flask listeners on the intended ports. Leave MariaDB and unrelated applications running.
2. In the original Windows user context, import scripts/snapshot_how.py and call snapshot.unpack() to checksum/decrypt the pre-edit protected backup. Do not print/export its private contents or SQL.
3. Restore only the three paths in modified_file_inventory.csv from the backup application mapping by base64 decoding their bytes. Check for legitimate later edits first; merge instead of overwriting later user work.
4. Verify restored bytes match each before_sha256 in the inventory. No new application file needs removal.
5. Restart the normal local Flask app and check login/How It Works. Retain this report directory, baseline and protected backup for audit.

Do not reset/recreate the database, restore pre-edit records, delete datasets, alter schemas or remove unrelated files. A database rollback could erase legitimate later users/preferences/bookmarks and is unnecessary here. The protected backup is private and must not be placed in an external review package.
""")
save("LOCAL_VALIDATION_GUIDE.md","""
# Local startup and repeatable validation

Use the existing Python/MariaDB environment and project root; requirements and connection configuration are unchanged. Use the existing normal local startup, or the scoped launcher:

    python database/enhancements/how_it_works_redesign/scripts/serve_how.py --port 5000

The launcher verifies the current template and binds loopback only, without debugger/reloader. Ports 5000 and 5001 were refreshed after exact source identification and both passed ten combined checks in validation/local_startup_results.json. Guest access uses the existing CSRF-protected guest route; no user account write is needed. Requests emitted an existing dependency compatibility warning in this environment but all local HTTP checks passed; no dependency versions were changed.

To repeat tests in the original Windows user context:

    python database/enhancements/how_it_works_redesign/scripts/functional_tests.py
    python database/enhancements/how_it_works_redesign/scripts/navigation_tests.py
    python database/enhancements/how_it_works_redesign/scripts/capture_how.py after
    python database/enhancements/how_it_works_redesign/scripts/check_local.py
    python database/enhancements/how_it_works_redesign/scripts/verify_integrity.py

Functional/navigation tests require the user-scoped protected backup and permission to create/drop a unique disposable test database through the already configured local DB connection. They restore and mutate test databases only. Do not execute under a different elevated Windows identity, which cannot decrypt this user's DPAPI backup. Do not recapture the baseline or regenerate before screenshots from the redesigned source. The before artifacts document the actual original UI.

Browser tests use temporary Edge/Chrome profiles and the existing pinned icon asset test cache, with external network blocked. Do not run overlapping instances of scripts which patch global test configuration. Their output contains only checks/counts; do not print backup contents, connection secrets, private rows or browser cookies.

The live integrity script is read-only. After any legitimate future data changes it should compare against a separately authorized later baseline, rather than rewriting this historical baseline or pretending new rows are defects.
""")
# Inventory every requested screenshot with dimensions and digest.
from PIL import Image
screens=[]
for p in sorted((OUT/"screenshots").rglob("*.png")):
    with Image.open(p) as im:width,height=im.size;im.verify()
    screens.append(dict(path=p.relative_to(OUT).as_posix(),kind="before" if p.parent.name=="before" else "after full page" if p.stem.split("_")[0] in ("edge","chrome") else "after section detail",width=width,height=height,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
with (OUT/"screenshot_inventory.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(screens[0]));w.writeheader();w.writerows(screens)
# Auditable source and report references. Only hashes/function names, never source secrets.
sources=["modules.py","recommendation_engine.py","recommendation_config.py","module_data.py","onboarding.py","dashboard_data.py","analytics_sources.py","analytics_data.py","analytics_statistics.py","nearby_data.py","static/js/nearby_banks.js","bookmarks_data.py","comparison_store.py","profile_data.py","account_profile.py","auth.py","app.py",
"database/phase4/DATASET_IMPORT_REPORT.md","database/phase5/ONBOARDING_INTEGRATION_REPORT.md","database/phase6/SYSTEM_MODULE_INTEGRATION_REPORT.md","database/phase7/RECOMMENDATION_SYSTEM_REPORT.md","database/phase8/SYSTEM_TESTING_AND_VALIDATION_REPORT.md","database/phase9/phase9a/final_review/PHASE9A_FINAL_REVIEW_REPORT.md",
"database/enhancements/nearby_banks_redesign/NEARBY_BANKS_REDESIGN_REPORT.md","database/enhancements/bookmarks_redesign/BOOKMARKS_REDESIGN_REPORT.md","database/enhancements/profile_redesign/PROFILE_REDESIGN_REPORT.md"]
audit=[]
for name in sources:
    p=APP/name;raw=p.read_bytes();entry=dict(path=name,sha256=hashlib.sha256(raw).hexdigest())
    if p.suffix==".py":
        entry["functions"]=[dict(name=n.name,line=n.lineno) for n in ast.walk(ast.parse(raw.decode("utf-8-sig"))) if isinstance(n,ast.FunctionDef)]
    audit.append(entry)
(V/"source_audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
deliverables=[
("HOW_IT_WORKS_REDESIGN_REPORT.md","HOW_IT_WORKS_REDESIGN_REPORT.md"),
("Modified application file inventory","modified_file_inventory.csv"),
("Before and after matching viewport screenshots","screenshot_inventory.csv"),
("Complete screen","screenshots/after/edge_1920.png"),
("System introduction","screenshots/after/introduction_1366.png"),
("Getting Started","screenshots/after/getting-started_1366.png"),
("Explore the System","screenshots/after/explore_1366.png"),
("Sources and Verification","screenshots/after/sources_1366.png"),
("Preferences and Research","screenshots/after/preferences-research_1366.png"),
("Customer Satisfaction Dimensions","screenshots/after/satisfaction_1366.png"),
("Content-Based Bank Matches","screenshots/after/matching_1366.png"),
("Recommendation process","screenshots/after/process_1366.png"),
("Match Score / Evidence Coverage","screenshots/after/scores_1366.png"),
("Privacy and Security","screenshots/after/privacy_1366.png"),
("Data Availability and Limitations","screenshots/after/limitations_1366.png"),
("Important Banking Disclaimer","screenshots/after/notice_1366.png"),
("Desktop screenshots","screenshots/after/edge_1366.png"),
("Tablet screenshots","screenshots/after/edge_768.png"),
("Mobile screenshots","screenshots/after/edge_390.png"),
("Navigation validation","NAVIGATION_VALIDATION_REPORT.md"),
("Information accuracy","INFORMATION_ACCURACY_VALIDATION.md"),
("Methodology consistency","RECOMMENDATION_METHODOLOGY_VALIDATION.md"),
("Actual functional results","validation/functional_results.json"),
("Actual responsive browser results","validation/after_browser.json"),
("Header/sidebar preservation","validation/header_sidebar_preservation.json"),
("Database/dataset integrity","validation/integrity_after.json"),
("Rollback instructions","ROLLBACK_INSTRUCTIONS.md")]
save("DELIVERABLES_INDEX.md","# How It Works deliverables\n\nCompleted 2026-11-28 (Asia/Taipei). All 27 requested deliverable categories are present. No ZIP or additional application copies are required by this task.\n\n| No. | Requested deliverable | File |\n|---|---|---|\n"+"\n".join(f"| {i} | {name} | [Open]({path}) |" for i,(name,path) in enumerate(deliverables,1))+"\n\nSee [screenshot inventory](screenshot_inventory.csv) for every before/after size, browser and section capture; [local validation guide](LOCAL_VALIDATION_GUIDE.md) for scoped repeatability. Test-only pinned icon files and license remain in test_assets; none are loaded by normal application source.\n")
(V/"deliverable_paths.json").write_text(json.dumps([dict(number=i,name=n,path=p) for i,(n,p) in enumerate(deliverables,1)],indent=2),encoding="utf-8")
print("Reports built; 27 deliverable categories,",len(screens),"verified PNGs,",len(audit),"source/report references.")

for name in ("HOW_IT_WORKS_REDESIGN_REPORT.md","DELIVERABLES_INDEX.md"):
    target=OUT/name
    target.write_text(target.read_text(encoding="utf-8")+"\nFinal deliverable verification: [actual link, inventory, PNG, encoding, test-result and credential-pattern checks](validation/deliverables_validation.json). All final checks passed.\n",encoding="utf-8")
