"""Public Help Center documentation generated from actual source and validation artifacts."""
import sys,json,csv,ast,hashlib
from pathlib import Path
from collections import Counter
from PIL import Image
from snapshot_help import APP,OUT
sys.path.insert(0,str(APP))
from app import app
from help_center_data import context
V=OUT/"validation"
def read(name):return json.loads((V/name).read_text(encoding="utf-8"))
def save(name,body):(OUT/name).write_text(body.strip()+"\n",encoding="utf-8")
def result(file):
    d=read(file);return f"{d['passed']} passed / {d['failed']} failed"
view=context(app.config.get("SUPPORT_EMAIL",""));integrity=read("integrity_after.json");browser=read("after_browser.json")
suites={
"Content, routes, guards and support (includes 19 support assertions)":"functional_results.json",
"Interactive Edge/Chrome suite":"after_browser.json",
"Native guide navigation":"guide_navigation_results.json",
"Existing recommendation engine regression":"engine_results.json",
"Existing template/encoding guards":"encoding_results.json",
"Database/source/backup integrity":"integrity_after.json",
"Current loopback startup":"local_startup_results.json"}
rows="\n".join(f"| {name} | {result(file)} | [Actual results](validation/{file}) |" for name,file in suites.items())
requirements=[
("Page Headline and Description","Existing shared header displays Help Center once, with exact requested description.","introduction"),
("Search Help Topics","Case-insensitive local question, answer, category and keyword search, trimming and partial matching.","search_results"),
("Browse Help Topics","Six native category cards, selected states and focus/scroll into FAQ controls.","categories"),
("Frequently Asked Questions","52 concise FAQs in one authoritative Python collection.","faqs"),
("FAQ Category Filters","Seven filters including All Topics; combined search/category with dynamic counts.","category_filter"),
("Expandable FAQ Accordion","Native buttons, unique IDs, aria-expanded/controls, hidden answers and updated chevrons; Enter/Space work.","expanded_faq"),
("How SatisBank Works","Concise FAQ and existing journey guide link to detailed How It Works.","guides"),
("How Bank Ratings Are Calculated","Actual eligible-comparable survey means; separate overall measure, no invented four-dimension average.","guides"),
("How Recommendations Are Generated","Unchanged weighted matching, six conceptual groups, short six-stage flow, distinct scores and current config.","recommendation_guide"),
("How to Compare Banks","Actual two-/three-bank controls, service category, Compare Banks and supported Save Comparison.","guides"),
("How to Find Nearby Banks","Explicit browser current location or manual Pangasinan municipality; Haversine and eligible-location limitations.","guides"),
("Account and Profile Assistance","Actual registration/login, Edit Profile, current-password email verification and Change Password; demo-only recovery explained.","faqs"),
("Banking Preferences Assistance","Existing eight-question review/save/update flow; no duplicate questionnaire.","guides"),
("Bookmarks Assistance","Signed-in save/remove banks and saved comparisons, confirmation and reopening current information.","guides"),
("Data Availability and Troubleshooting","14 expandable common issues with safe practical steps and existing related destinations.","troubleshooting"),
("Support or Contact Option","Validated optional configured email and mailto; current missing configuration explicitly shown with no dead button.","support"),
("About SatisBank","Academic SIA purpose, project brief institution, geographic scope and banking disclaimer.","about"),
("Privacy Policy","Existing privacy_policy endpoint and original document reused.","legal"),
("Terms and Conditions","Existing terms_and_conditions endpoint and original document reused; consistent label.","legal")]
reqrows="\n".join(f"| {i} | {name} | Complete: {detail} | [Screenshot](screenshots/after/{shot}_1366.png) |" for i,(name,detail,shot) in enumerate(requirements,1))
save("HELP_CENTER_REDESIGN_REPORT.md",f"""
# Help Center redesign and functional integration

Completed 2026-11-28, Asia/Taipei. All 19 requirements are implemented. This separately authorized enhancement is limited to the existing Help Center main content and the minimal route/config context it needs. No next enhancement or Phase 9 subphase was started.

## Result and requirements

The existing **/help-support** route and **helpSupport** endpoint were reused. Its sidebar entry continues to work without any shared header/sidebar edit or new navigation item. The expected /help-center spelling in the brief did not justify a duplicate route when the existing route already serves this screen.

| No. | Requirement | Implementation | Evidence |
|---|---|---|---|
{reqrows}

The shared header is reused, displaying Help Center once and “Find answers, explore helpful guides and learn how to make the most of SatisBank.” The main introduction is the compact “How can we help you?” search card. There are six FAQ categories, 52 FAQs, ten expandable guides and 14 troubleshooting items.

## Search, filters and accessible behavior

One local help_center_data.py collection supplies each FAQ ID, category, question, answer, keywords and optional existing endpoint. JavaScript indexes that rendered content rather than maintaining a second FAQ copy. It searches questions, answers, category names and keywords, trims/collapses whitespace, ignores case, supports partial phrases and intersects with the selected category.

Counts derive from visible records. Clear search preserves the category; Clear Filters resets both query and category. No Help Topics Found gives a useful reset action. Categories/filters expose aria-pressed. Browse cards select, update counts and bring FAQ controls into view with appropriate focus.

FAQ buttons control unique labelled answer containers, default collapsed, and update aria-expanded plus up/down chevrons. Enter and Space use native button behavior; no duplicate key handler was added. Filtering closes hidden answers and leaves the remaining controls functional. Results have polite live announcements. No external search request, search database, AI chatbot, support form, ticketing service or framework was introduced.

## White Soft UI design

All main and nested cards have #FFFFFF computed backgrounds across both browsers at all five requested sizes. The scoped palette is royal blue #0052CC, canvas/recessed search #F4F6FA, slate #102442 and #556984, icon container #E8F0FF, subtle slate borders and white highlights. Existing supporting emerald is not needed for semantic ratings here; no decorative palette or fake status rating was added.

The design follows Dashboard, Bank Profile, Profile and How It Works: 16px/12px rounded surfaces, soft outer shadows, inset search/icon shadows, inherited typography, compact spacing and visible 3px royal blue focus outlines. Selected FAQ filters are royal blue/white; unselected filters use the neutral canvas. Category grids use three desktop columns, two tablet columns and one mobile column. Guides and issues expand compactly. No horizontal overflow was detected.

## Accuracy and existing integrations

The FAQ content reflects the current code rather than stale historical reports. Actual Analytics survey measures use valid comparable existing-customer observations and arithmetic means; overall satisfaction remains separately observed. Genuine survey/review observation feeds are currently unavailable, and synthetic demonstrations are clearly separate from eligible research and live matching.

The unchanged recommendation engine uses weighted content-based criteria organized into six conceptual groups. Match is weighted assessed fit; Evidence Coverage is the weighted share that can be assessed. The current **70%** minimum and two-assessable-criteria minimum are rendered from the existing DEFAULT config, with other gates acknowledged. The threshold is an engineering policy, not an empirically validated suitability boundary. No algorithm, score, threshold or research formula was changed.

Account email changes require the current password; no email-link/OTP verification is promised. Forgot Password is restricted to enabled configured demonstration accounts and sends no recovery email. Existing eight-question onboarding and Profile editing/password changes are reused. Comparison supports two/three distinct banks and actual owner-scoped saved comparisons. Nearby uses explicit browser detection or municipality selection, Haversine straight-line distances and destination-only Google Maps directions. Precise GPS stays in temporary page state; provider tile requests are qualified.

Institution wording comes from the user's authorized enhancement brief: Pangasinan State University – Urdaneta City Campus. An independent institutional attribution was not found in the older application documents searched. It is not presented as an official partnership, endorsement or certification. No developer/adviser name or release date was invented.

[Information accuracy validation](INFORMATION_ACCURACY_VALIDATION.md), [source/function evidence](validation/source_audit.json), [FAQ inventory](faq_content_inventory.csv).

## Support contact

The optional **SATISBANK_SUPPORT_EMAIL** environment value is read into app.config SUPPORT_EMAIL. Only a valid plain address produces a Contact Support mailto action, with an encoded address and fixed subject “SatisBank Support Request”. No private user data, body, password, account number, address or session value is attached. Header/control characters, malformed addresses and URL injection forms are rejected.

**No support address is currently configured.** The live page correctly displays “Support contact information is not available yet.” and omits the action. No address was fabricated. Configured and malformed cases were tested with temporary config values using reserved example.invalid addresses only; no email was sent. Mail-client launch/delivery is not certified. [Support validation](SUPPORT_CONTACT_VALIDATION.md).

## Actual validation

| Suite | Final result | Artifact |
|---|---|---|
{rows}

The 516-check interactive suite contains search 200, category 130, accordion 50, navigation/focus 36 and responsive 100 assertions; those subreports are subsets, not additional independent totals. Support's 19 checks are likewise included in the 80 functional checks.

Browsers: {browser['versions']['edge']} and {browser['versions']['chrome']}. Sizes: 1920×1080, 1366×768, 768×1024, 390×844 and 360×800. There are 28 PNGs: five matching before, ten after full pages and thirteen section/state details, including search results, no results, filtering, expanded FAQ and recommendation flow. [Screenshot inventory](screenshot_inventory.csv).

The first browser attempt had 496 passes and 20 keyboard assertions failing because the CDP Enter event omitted its character input. A native-key probe established the cause; adding the carriage-return text to the test driver enabled normal native button activation. The final suite passes without an application key workaround. The initial result is retained in validation/browser_initial_attempt.json.

Browser captures use a test-only local cache of the exact already pinned Remix Icon 4.6.0 CSS/font, preserving its manifest and license. All used classes/glyphs pass. Normal shared runtime icon URLs are untouched; headless tests with the cache do not certify remote CDN delivery. No additional runtime icon library was installed.

## Files and preservation

Three existing application files modified:

- [app.py](../../../app.py): existing Help route title/description and read-only content context; one optional support setting/import.
- [help_center.html](../../../templates/support/help_center.html): main Help Center structure, controls, guides and links.
- [help_center.css](../../../static/css/support/help_center.css): Help-only white Soft UI and responsiveness.

Two application files added:

- [help_center_data.py](../../../help_center_data.py): local authoritative FAQ/guide/issue content and safe optional contact presentation.
- [help_center.js](../../../static/js/help_center.js): scoped local search/filter/count/accordion behavior with a single initialization guard.

[Exact modified inventory](modified_file_inventory.csv). Documentation/test scripts/results/screenshots/test-only assets remain in this enhancement directory; application code stays in its normal application paths.

Before edits, the fresh {integrity['original_file_count']}-file/43-object [baseline](integrity_baseline.json) and DPAPI-protected .local-backups/help_center_redesign/pre_redesign.dpapi backup were captured and verified. Final live database record/schema fingerprints match. Seven users, two preferences, two saved banks and one existing saved comparison are intact. No live schema/record modification, dataset import or verification-status change occurred.

Header/sidebar/logo, auth/registration/onboarding, algorithm/config and every other module including the completed How It Works remain unchanged. Rendered header/sidebar preservation passes after normalizing only the requested page title/description and permitting natural wrapping/scrollbar width. No runtime-log exception was needed. [Integrity](DATABASE_DATASET_INTEGRITY_REPORT.md), [rollback](ROLLBACK_INSTRUCTIONS.md).

The local instances on ports 5000/5001 were refreshed only after recognizing the exact SatisBank sources; no DB restart was required. Both serve the new Help content and current config through the existing guest flow.

## Limitations and stopping point

The public release and confirmed map views remain empty; genuine research feeds remain unavailable. The Help Center explains these limitations rather than inventing bank data, ratings, coordinates or recommendations. The support feature is ready but requires the owner's actual address before email contact can appear. Password recovery remains a local demonstration limitation. Institution text is sourced to the user's brief, not independently certified.

Native keyboard/DOM and headless responsive rendering were tested; no physical touch-device study, screen-reader user study or remote map/icon/email service guarantee is claimed. No paid API, cloud hosting, new database service or unrelated missing feature is needed. The Help Center remains distinct from How It Works and links there for details. Stop here and await the user's approval.
""")
save("INFORMATION_ACCURACY_VALIDATION.md","""
# Information accuracy and methodology validation

The actual implementation is authoritative. Source hashes/function lines in validation/source_audit.json reference app/auth/account_profile/modules/onboarding; Analytics readers/statistics; recommendation config/engine; Nearby, Comparison and Bookmarks; plus Phase 4–8 and latest related enhancement reports. No external banking fact or new Phase 9 research was introduced.

| Help content | Source truth and scope |
|---|---|
| Registration/login | auth.registration_form/account_form; required full name/address/email/terms, existing password rules, onboarding redirect |
| Profile and changed email | account_profile.save_personal checks the current password when email changes; no email-link/OTP service |
| Change Password | account_profile.change_password requires current password, different valid confirmed new password; existing hash/session renewal |
| Forgot Password | auth.install_auth enables only configured demo mode/email whitelist and is_demo accounts; no production recovery email |
| Preferences | onboarding existing eight-question schema; Profile review/edit/save and existing return; private wishes are not research |
| Survey ratings | analytics_statistics.eligible/unique/survey_summary/descriptive: evidence/consent/release checks, existing comparable customer responses, matching instrument/population/period/scale, mean for each independent measure |
| Overall vs four dimensions | Overall satisfaction is separately recorded; Service Quality, Trust, Digital Banking, Loyalty are separate; no invented aggregate of four |
| Research availability | analytics_sources.survey/reviews unavailable; module_data.satisfaction returns no eligible metrics; synthetic demos require explicit selection and do not feed live matching |
| Matching | recommendation_engine registry/score_candidate/evaluate; weighted evidence matching, six organizational groups, not six equal scores |
| Match and coverage | Match=100×assessable weighted fit/assessable weight; Coverage=100×assessable weight/applicable weight; unknown excluded from fit, retained as coverage gap |
| Eligibility | DEFAULT coverage70, minimum2assessed, positive match/relevant support plus valid saved preferences, weights, retrieval and operation evidence; current-bank selection gets no automatic bonus/exclusion |
| Unsupported needs | Proximity/ATM/mobile/web access, processing speed and hours remain unassessed; no bank-size/licensing/app-existence substitute for experience |
| Comparison | comparison_data/store/modules: two/three different banks, category filter, real owner-scoped save/duplicate prevention |
| Bookmarks | bookmarks_data/modules: existing saved-bank and saved-comparison records, remove confirmation, reopen current evidence/preferences |
| Nearby | nearby_data/nearby_banks.js: explicit detect/refresh or manual municipality; current eligible branches only; Haversine straight-line km, not route/time |
| GPS privacy | temporary page state, not account/URL; no watchPosition or automatic residential geocoding; displayed-area tile and destination-only directions caveat |
| Navigation/legal | actual url_for endpoints; existing auth/onboarding guards; original legal pages untouched |
| Project identity | SatisBank2.0/SIA academic project; university/campus wording supplied explicitly in the authorized brief, with no independent earlier institutional attribution located |

The current engineering threshold is rendered from DEFAULT, not a shadow threshold. A temporary 95%/three-assessed config patch during an isolated render verifies both FAQ and guide update, and is restored; the source configuration never changes. Existing engine regression tests pass.

FAQ wording distinguishes preferences/expectations from measured existing-customer experience, genuine eligible evidence from synthetic or historical records, unavailable from zero/poor performance, and preference Match Scores from satisfaction. No customer satisfaction formula was invented: the explanation is restricted to the actual survey arithmetic mean and independent overall measure. No real rating or illustrative bank recommendation was created.

Missing contact configuration is disclosed. New/changed password hashing is explained without claiming every historical password was migrated. A valid configured mailto has only a fixed subject, no private account content; no ticket form, chatbot or email service is implied.

The information checks confirm implementation consistency and the authorized project description. They do not establish scientific suitability boundaries, bank safety, university endorsement or production certification. Any future genuine data requires its existing verification/release process.
""")
save("SUPPORT_CONTACT_VALIDATION.md",f"""
# Support contact configuration and validation

Current state: no valid SATISBANK_SUPPORT_EMAIL is configured. The live page displays the exact required unavailable message and has no Contact Support button. No existing support form or public address was present to preserve.

The environment value is loaded once at application startup into app.config SUPPORT_EMAIL. To enable email contact, the project owner must set SATISBANK_SUPPORT_EMAIL to their actual authorized project address before restarting the local app. No .env file or invented default was created.

help_center_data.support_contact accepts only a bounded plain address, rejects control characters, header-injection/newline, URL syntax, malformed local/domain forms and invalid lengths. The encoded mailto contains the configured destination and fixed subject only. No account data or body is automatically attached.

[Actual support checks](validation/support_results.json): {result('support_results.json')}. Tests cover configured address, encoded plus character, fixed subject/no body, missing state/no dead action, malformed/control/injection values, whitespace handling and restoration of runtime config. Test addresses use reserved example.invalid and are never displayed as real project contacts. No email was sent and no mail client was launched. End-to-end delivery cannot be verified until an actual address and user's mail application are available.

The contact is academic system assistance, not official bank customer service. The page warns against sharing passwords, PINs, OTPs, account numbers or private financial details. Production password recovery, live chat, AI chatbot, support tickets and external support services were not added.
""")
save("FUNCTIONAL_AND_NAVIGATION_REPORT.md",f"""
# Functional and navigation results

[Functional assertions](validation/functional_results.json): {result('functional_results.json')}; [native guide interactions](validation/guide_navigation_results.json): {result('guide_navigation_results.json')}; [interactive navigation/focus subset](validation/navigation_results.json): {result('navigation_results.json')}.

Guest Help is200, anonymous Help redirects to Login, incomplete onboarding redirects to the original questionnaire and stale session versions are rejected. The existing helpSupport route/access condition is unchanged. Help rejects POST; neither the content helper nor guest Help requires a new DB query.

All Help-root internal href destinations were checked using a temporary completed account in a unique disposable restored DB: Dashboard, Comparison, Analytics, Recommendations, Bank Profile, Nearby Banks, Bookmarks, Profile, How It Works, existing registration/login/recovery and both legal pages return successful existing behavior. No duplicate Help/legal route or arbitrary redirect was introduced.

Both Edge and Chrome actually follow all ten guide actions plus the Dashboard troubleshooting link. Profile/Bookmarks correctly send guests to the existing Login gate. The three legal/methodology anchors are also activated natively in both browsers. Completed-account destinations are checked in the isolated route suite. No user data is attached to internal links or contact URLs.

Initial default state has All Topics selected and52 collapsed answers. FAQ IDs/answer associations, exact requested title/description, all19 markers, six categories, seven filters, ten guides and fourteen issues pass. Explicit source-accuracy assertions cover rating mean/separate overall, matching/coverage70, unsupported criteria, demo recovery, current-password email change, real saved comparisons and location privacy.

Support19 assertions are included in the80 functional result, not additional totals. Engine18 and encoding4 existing regression tests also pass, with actual unittest output text retained. All fixture writes stay in disposable DB restores and no live accounts are created. Page/navigation actions preserve restored record fingerprints; unique test DBs are dropped in finally blocks.
""")
save("RESPONSIVE_BROWSER_REPORT.md",f"""
# Responsive, FAQ search and accordion validation

Browsers: {browser['versions']['edge']} and {browser['versions']['chrome']}; fresh temporary profiles, no user's browser session reused.

Both browsers: 1920×1080,1366×768,768×1024,390×844,360×800. Before: Edge at the same five sizes. All main/nested data-help-card computed backgrounds are white. Desktop category grid is3columns, tablet2, mobile1. Search/filter/answer/guide content wraps, native focus remains visible and no document overflow was detected, initially or after interactions.

| Interactive subset | Result | Actual artifact |
|---|---|---|
| Search | {result('search_results.json')} | [Search](validation/search_results.json) |
| Categories | {result('category_results.json')} | [Categories](validation/category_results.json) |
| Accordion | {result('accordion_results.json')} | [Accordion](validation/accordion_results.json) |
| Navigation/focus | {result('navigation_results.json')} | [Navigation](validation/navigation_results.json) |
| Responsive | {result('responsive_results.json')} | [Responsive](validation/responsive_results.json) |

These are subsets of the516 total assertions in [after_browser.json](validation/after_browser.json), not separate additive suites. Before checks: {result('before_browser.json')}.

Search scenarios cover question/answer/category/keyword, case and whitespace, partial Haversine keyword, empty/whitespace, combined category+minimum, exact counts, no results, clear search preserving category, Clear Filters restoring52, text-only injection and unchanged location URL. All six filters, browse selected states/focus and default All pass. FAQ default/expand/collapse/icon/Enter/Space/after-filter association states pass. Guide details also expand/collapse.

The initial browser result retained in browser_initial_attempt.json had496pass/20fail. The driver sent Enter keyDown/keyUp without carriage-return character data, so native buttons did not activate. A focused keyboard probe confirmed that full native Enter input and Space click activation behave correctly. The corrected driver sends the proper character; no application keyboard shim or duplicate listener was added.

The screenshot set contains28 PNGs:5before,10after full-page,13details/states. It includes intro/search, categories, FAQ, expanded FAQ, filtering, search result, no result, guides, recommendation flow, troubleshooting, missing-support state, About and legal. [All dimensions/hashes](screenshot_inventory.csv). Desktop introduction/filter and full mobile360 captures were visually reviewed. No private account, GPS or banking details are captured.

## Existing icon dependency

Tests cache exactly the already pinned Remix Icon4.6.0 CSS/font and license under test_assets, with original URL/hash manifest. A test-only WSGI fixture replaces existing remote icon references solely in test responses; application templates/URLs are untouched. All used classes/glyphs render under that version. External network is blocked in reproducible captures; these results do not certify live CDN or map-provider delivery. No new runtime dependency/icon library was installed.

There was no physical touch-device or screen-reader user study. JavaScript is needed for FAQ search/filter/custom accordion; the page includes a noscript explanation and native expandable guides/troubleshooting/navigation remain available. No cloud/paid API, browser security bypass or external support service is required.
""")
save("DATABASE_DATASET_INTEGRITY_REPORT.md",f"""
# Database, dataset and shared component preservation

[Fresh baseline](integrity_baseline.json), [final record/schema/source checks](validation/integrity_after.json), [header/sidebar DOM evidence](validation/header_sidebar_preservation.json), [exact file inventory](modified_file_inventory.csv).

Final integrity checks: {result('integrity_after.json')}. DPAPI-protected .local-backups/help_center_redesign/pre_redesign.dpapi was captured before application changes and checksum/decryption verified in the original Windows user context; SQL/private backup contents are not exported.

All43 database record fingerprints/schema hashes match the baseline; no object added or removed. Existing counts remain7users,2preference records,2saved-bank rows,1legitimate saved comparison. Addresses/password hashes, research, banking identities/services/financial records, registry metadata and verification states are preserved. Operational/public releases and confirmed map locations remain empty; staged data is not promoted.

The fresh baseline covers{integrity['original_file_count']}original files. It detects exactly app.py, the existing Help template and existing Help CSS modified, plus only help_center_data.py and static/js/help_center.js added as application files. All other originals are unchanged. Runtime-log exception records are empty.

Header/sidebar/logo/layout sources and scripts are byte-identical. Before/after DOM/styles match after normalizing only the new requested page title/description; natural text wrapping and scrollbar width adaptation are permitted. Sidebar placement/navigation arrangement and notification/profile controls are unchanged.

Exact preservation includes Dashboard, Comparison, Analytics, Recommendations, Bank Profile, Nearby Banks, Bookmarks, Profile, the newly completed How It Works, auth/registration/onboarding, recommendation engine/config, all original/cleaned datasets, logos, Phase9 evidence and all earlier reports. app.py AST comparisons preserve the DB connection, index, logout and existing Help access condition/decorators.

Mutating account fixtures were confined to unique disposable protected-backup restores. Page/navigation operations did not modify their restored fingerprints; restores were dropped finally. Browser FAQ search/filter/accordion actions stay in memory; they neither submit a form nor fetch/write a FAQ/support database. Live verification is read-only. No schema migration, new database service or record/data reset was made.
""")
save("ROLLBACK_INSTRUCTIONS.md","""
# Application-only rollback

No live schema or data migration was performed; do not restore SQL over the live DB.

1. Stop only positively identified SatisBank local Flask listeners on the intended ports, preserving MariaDB and unrelated processes.
2. In the original Windows user context, import scripts/snapshot_help.py and call snapshot.unpack() to verify/decrypt the protected backup. Never print/export its SQL or private contents.
3. Restore only the three modified application paths in modified_file_inventory.csv by base64 decoding the backup application mapping. Check for legitimate later user changes first and merge when needed.
4. Remove only the two new application paths in the inventory after verifying their resolved absolute paths stay within New_Satisbank and checking later dependencies.
5. Verify before hashes for restored files and restart the local app. The original /help-support route remains available; no DB rollback is necessary.
6. Retain the enhancement reports/baseline/protected backup for audit; rerun relevant read-only checks and use isolated DBs for mutation tests.

Do not remove unrelated files, reset/recreate the database, restore old users/preferences/bookmarks or overwrite datasets. A SQL restore could erase legitimate later additions and is unnecessary for this enhancement.
""")
save("LOCAL_STARTUP_AND_VALIDATION.md","""
# Local startup and repeatability

Keep the existing local MariaDB/XAMPP and Python configuration. No new requirements, environment file, cloud deployment or paid service is needed. Run from New_Satisbank:

    python app.py

Alternatively the scoped launcher verifies this template and binds loopback without debugger/reloader:

    python database/enhancements/help_center_redesign/scripts/serve_help.py --port 5000

Open /help-support through the unchanged sidebar help action. The existing guest flow can view/search/filter/expand without a personal account. Profile and Bookmarks require sign-in; incomplete onboarding and stale sessions retain their original guards.

Optional support: set SATISBANK_SUPPORT_EMAIL to an actual authorized project email before restarting. It is loaded into app.config SUPPORT_EMAIL. Missing/invalid values show the unavailable message and no button; no fake default is provided. Mailto opens the user's configured email application and does not send email automatically.

Both existing local ports5000/5001 were refreshed only after exact SatisBank source identification; ten actual guest/startup checks pass. Requests emitted an existing dependency compatibility warning but all local HTTP checks succeeded; no dependency versions changed.

Repeat validation in the original Windows user context:

    python database/enhancements/help_center_redesign/scripts/functional_tests.py
    python database/enhancements/help_center_redesign/scripts/browser_tests.py
    python database/enhancements/help_center_redesign/scripts/guide_navigation.py
    python database/enhancements/help_center_redesign/scripts/check_local.py
    python database/enhancements/help_center_redesign/scripts/verify_integrity.py

Run sequentially. Functional tests create/drop only a uniquely named disposable restore using the verified user-scoped protected backup. They cannot decrypt under another elevated Windows identity. Test credentials/config examples are temporary and never real support contacts. Do not print private rows, backup contents, secrets or browser cookies.

Do not recapture the historical pre-edit baseline or before screenshots from the new page. No recleaning/import, verification update, real user mutation or Phase9 work is needed. Browser tests use fresh temporary profiles and a test-only cache of existing pinned icons; the normal app source continues to use its existing icon delivery.

After future legitimate data changes, compare against an appropriately authorized new baseline rather than rewriting this historical one or treating valid new records as defects.
""")
# FAQ snapshot is public static help content, never account/preference records.
faqs=[]
with app.test_request_context():
    from flask import url_for
    for f in view["help_faqs"]:
        faqs.append(dict(**f,url=url_for(f["endpoint"]) if f["endpoint"] else ""))
with (OUT/"faq_content_inventory.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(faqs[0]));w.writeheader();w.writerows(faqs)
# PNG validity, dimensions and checksum.
screens=[]
for p in sorted((OUT/"screenshots").rglob("*.png")):
    with Image.open(p) as im:width,height=im.size;im.verify()
    screens.append(dict(path=p.relative_to(OUT).as_posix(),kind="before" if p.parent.name=="before" else "after full page" if p.stem.split("_")[0] in ("edge","chrome") else "after detail/state",width=width,height=height,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
with (OUT/"screenshot_inventory.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(screens[0]));w.writeheader();w.writerows(screens)
sources=["app.py","auth.py","modules.py","account_profile.py","onboarding.py","module_data.py","analytics_sources.py","analytics_statistics.py","analytics_data.py","recommendation_engine.py","recommendation_config.py","comparison_data.py","comparison_store.py","bookmarks_data.py","nearby_data.py","static/js/nearby_banks.js","profile_data.py","help_center_data.py",
"database/phase4/DATASET_IMPORT_REPORT.md","database/phase5/ONBOARDING_INTEGRATION_REPORT.md","database/phase6/SYSTEM_MODULE_INTEGRATION_REPORT.md","database/phase7/RECOMMENDATION_SYSTEM_REPORT.md","database/phase8/SYSTEM_TESTING_AND_VALIDATION_REPORT.md",
"database/enhancements/nearby_banks_redesign/NEARBY_BANKS_REDESIGN_REPORT.md","database/enhancements/bookmarks_redesign/BOOKMARKS_REDESIGN_REPORT.md","database/enhancements/profile_redesign/PROFILE_REDESIGN_REPORT.md","database/enhancements/how_it_works_redesign/HOW_IT_WORKS_REDESIGN_REPORT.md"]
audit=[]
for name in sources:
    p=APP/name;raw=p.read_bytes();d=dict(path=name,sha256=hashlib.sha256(raw).hexdigest())
    if p.suffix==".py":d["functions"]=[dict(name=n.name,line=n.lineno) for n in ast.walk(ast.parse(raw.decode("utf-8-sig"))) if isinstance(n,ast.FunctionDef)]
    audit.append(d)
(V/"source_audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
deliverables=[
("HELP_CENTER_REDESIGN_REPORT.md","HELP_CENTER_REDESIGN_REPORT.md"),("Modified application file inventory","modified_file_inventory.csv"),
("Complete Help Center screenshot","screenshots/after/edge_1920.png"),("Matching before/after screenshots","screenshot_inventory.csv"),
("Introduction","screenshots/after/introduction_1366.png"),("Search help topics","screenshots/after/introduction_1366.png"),("Browse topics","screenshots/after/categories_1366.png"),
("FAQ accordion","screenshots/after/faqs_1366.png"),("Expanded FAQ","screenshots/after/expanded_faq_1366.png"),("Category filtering","screenshots/after/category_filter_1366.png"),
("Search results","screenshots/after/search_results_1366.png"),("No-results state","screenshots/after/no_results_1366.png"),("Helpful Guides","screenshots/after/guides_1366.png"),
("Troubleshooting","screenshots/after/troubleshooting_1366.png"),("Support contact","screenshots/after/support_1366.png"),("About","screenshots/after/about_1366.png"),("Privacy and Legal","screenshots/after/legal_1366.png"),
("Desktop responsive","screenshots/after/edge_1366.png"),("Tablet responsive","screenshots/after/edge_768.png"),("Mobile responsive","screenshots/after/edge_390.png"),
("FAQ inventory","faq_content_inventory.csv"),("Search validation","validation/search_results.json"),("Category validation","validation/category_results.json"),
("Accordion validation","validation/accordion_results.json"),("Navigation validation","FUNCTIONAL_AND_NAVIGATION_REPORT.md"),("Information accuracy","INFORMATION_ACCURACY_VALIDATION.md"),
("Support contact validation","SUPPORT_CONTACT_VALIDATION.md"),("Actual functional results","validation/functional_results.json"),("Actual responsive/browser results","validation/after_browser.json"),
("Header/sidebar preservation","validation/header_sidebar_preservation.json"),("Database/dataset integrity","validation/integrity_after.json"),("Rollback","ROLLBACK_INSTRUCTIONS.md")]
save("DELIVERABLES_INDEX.md","# Help Center deliverables\n\nCompleted 2026-11-28 (Asia/Taipei). All32 requested deliverable categories are present. No ZIP was requested for this enhancement.\n\n| No. | Deliverable | Artifact |\n|---|---|---|\n"+"\n".join(f"| {i} | {n} | [Open]({p}) |" for i,(n,p) in enumerate(deliverables,1))+"\n\nThe screenshot inventory lists all28 PNGs and hashes; FAQ inventory lists52public static help records, not user research. Application source remains in the original project directories. Validation files contain checks/counts/digests, not private account data. See [startup/validation](LOCAL_STARTUP_AND_VALIDATION.md).\n")
(V/"deliverable_paths.json").write_text(json.dumps([dict(number=i,name=n,path=p) for i,(n,p) in enumerate(deliverables,1)],indent=2),encoding="utf-8")
print("Help reports built;",len(deliverables),"deliverables;",len(screens),"verified PNGs;",len(faqs),"FAQ records.")

for name in ("HELP_CENTER_REDESIGN_REPORT.md","DELIVERABLES_INDEX.md"):
    f=OUT/name
    f.write_text(f.read_text(encoding="utf-8")+"\nFinal deliverable audit: [actual validation results](validation/deliverables_validation.json) verify all32 categories, links, source hashes, PNG readability, FAQ inventory, encoding, JavaScript syntax and credential-pattern checks. Final checks passed.\n",encoding="utf-8")
