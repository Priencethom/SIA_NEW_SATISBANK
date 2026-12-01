# SatisBank 2.0 - UI/UX improvement and consistency report

Completed: 2026-11-28 (Asia/Taipei). Project root: C:/Users/Priencethom/Desktop/PRIENCETHOM/A - 4th Year/7_System Integration and Architecture/PROJECT/SatisBank2.0-main/New_Satisbank.

## A. Implementation summary

All 26 tracked UI requirements are implemented and verified. The user approved private profile-picture storage during this task, so that feature is completed rather than left pending. The existing users.profile_photo column is reused; no live schema migration or user-record update was performed.

### Shared layout and interactions

One shared stylesheet supplies the existing royal-blue, slate and teal palette, readable typography, white raised cards, consistent controls, status badges, dialogs and empty states. Header and sidebar scroll naturally with the page; existing mobile navigation and component markup remain intact. Their original component HTML/CSS files were not edited.

One reusable searchable-combobox implementation progressively enhances existing server-populated native selects. It preserves field names, canonical values, selected/default values, disabled options and form validation. It supports case-insensitive searching, mouse selection, Arrow Up/Down, Enter, Escape, outside dismissal, ARIA labels/state, a 250px scrollable list and no-result feedback. Nine existing selects are enhanced across the eight requested contexts because Nearby Banks already has two locality forms. AJAX replacement and reset paths reinitialize/synchronize the component. No bank/location list is hardcoded.

One escaped Flask flash outlet renders outside module/authentication cards as upper-right toasts. Success, error, warning and information messages have distinct existing icons/colors, a close button, stacked layout and a five-second dismissal timer that pauses during hover/focus. AJAX mutation responses use the same outlet; input-specific validation remains attached to forms. The existing persistent notification service is not activated or redesigned.

### Screen-specific behavior

- Dashboard: white card interiors; removed Quick Bank Comparison and its obsolete initialization, retaining real Comparison and bookmarks.
- Comparison: Bank 1/2/3 searchable in place, preserved distinct-bank/server rules, identity/logo/classification and status badge share a responsive header. Saved selections still persist; the duplicate Saved Comparisons list is removed, with saved comparisons available in Bookmarks/Save Banks only.
- Analytics: removed separate bank search and enhanced Bank; existing source/respondent/service filters, charts and explicitly synthetic mode remain functional.
- Recommendations: five gold/gray read-only stars reflect each saved importance value and accessible numerical meaning. Bank filtering uses one searchable field. Update Preferences opens the existing questionnaire in a dialog and refreshes preferences/results without navigation.
- Bank Profile: searchable classification replaces the separate search field; the visible internal identifier is removed while IDs remain in internal routes/forms/queries.
- Nearby Banks: existing bank and locality selects are searchable in place. Standalone locality/branch searches are removed. Locality synchronization, reset, Leaflet, explicit geolocation and privacy behavior remain functional.
- Profile: the same questionnaire dialog saves in place and synchronizes Recommendations. Existing Edit Profile and Change Password remain functional. Personal Information displays the saved own picture or default initials; Edit Profile supports upload and preview.
- How It Works: consistent raised white cards; four feature cards retained/improved with evidence-qualified descriptions. Removed How to Get Started and preserved its account/questionnaire/exploration/matching instructions in the Login tour.
- Login: public nine-step tour covers Dashboard, Comparison, Analytics, Recommendations, Bank Profile, Nearby Banks, Save Banks, Profile and How It Works. Next/Previous/Skip/Finish, progress and exit controls work without fetching protected screens. Existing login/registration/recovery/guest actions remain.

### Approved profile-picture implementation

The approval and proposal are in [PROFILE_PICTURE_PROPOSAL.md](PROFILE_PICTURE_PROPOSAL.md). The default private directory is instance/profile_photos, configurable with SATISBANK_PROFILE_PHOTO_DIR and excluded from source tracking. No directory or picture is fabricated for existing users on startup. All seven live accounts retained their existing default photo values.

Uploads accept JPG/JPEG, PNG and WebP only after actual decoding/format checks. They are capped at 2 MiB, 16 megapixels, and a bounded Profile multipart request. Animated, malformed, truncated, disguised and path-bearing uploads are rejected. Pillow strips metadata and normalizes to at most 512px WebP; original uploads are not kept. Pillow 12.2.0 was already installed; requirements.txt now declares it. No dependency was installed during this task.

Storage uses an owner-specific directory and random opaque keys. The existing account lock/transaction controls updates; failed transactions remove new files, and replacement removes the previous owned file after commit where filesystem access permits. Cleanup failure leaves a private orphan rather than undoing a committed account. Image responses derive ownership from the authenticated session, never from submitted user IDs or paths, and use no-store/nosniff protection. Personal information, passwords, sessions and existing notification enablement are preserved.

## B. Requirements completion checklist

| ID | Screen | Requested improvement | Status | Affected files | Testing result | Remarks |
| --- | --- | --- | --- | --- | --- | --- |
| UI-01 | All module screens | Natural sidebar/header scrolling | Completed | templates/base.html;static/css/ui_shared.css | Edge responsive scroll checks passed | Component files and existing mobile navigation preserved. |
| UI-02 | All screens | Shared readable typography | Completed | static/css/ui_shared.css | Desktop/tablet/mobile checks passed | Brand identity and numerical display hierarchy retained. |
| UI-03 | All screens | Consistent cards, controls and dialogs | Completed | static/css/ui_shared.css;templates/base.html;templates/auth/base_auth.html | Screenshots and responsive checks passed | Shared tokens extend existing styles. |
| UI-04 | All screens including Login/Registration | Reusable upper-right Flask flash toasts | Completed | templates/components/_toasts.html;static/js/ui_shared.js;static/css/ui_shared.css;templates/base.html;templates/auth/base_auth.html | Four severities, escaping, stacking, close, five-second dismissal and Login error passed | Field validation remains attached to its inputs. |
| UI-05 | Dashboard | White card interiors | Completed | static/css/ui_shared.css | White computed background at three widths passed | Existing charts, evidence and research calculations retained. |
| UI-06 | Dashboard | Remove Quick Bank Comparison card | Completed | templates/1-dashboard/dashboard.html;static/js/dashboard.js | Removal and Comparison regression passed | Actual Comparison route remains available. |
| UI-07 | Comparison | Searchable Bank 1/2/3 | Completed | templates/2-comparison/comparison.html;static/js/comparison.js;static/js/ui_shared.js | Typing, mouse, Arrow Up/Down, Enter, Escape, duplicate rules and AJAX refresh passed | Native names and canonical values retained. |
| UI-08 | Comparison / Bookmarks | Saved comparisons shown exclusively in Bookmarks | Completed | templates/2-comparison/comparison.html;static/js/comparison.js | Save and owned Bookmarks reflection passed | Existing records preserved; save controls remain. |
| UI-09 | Comparison | Align bank identity and status badge | Completed | templates/2-comparison/comparison.html;static/css/ui_shared.css | Two/three-bank and long-name mobile/tablet checks passed | Badge wraps safely when a single row cannot fit. |
| UI-10 | Analytics | Remove separate bank search; enhance Bank | Completed | templates/3-analytics/analytics.html;static/js/analytics.js;static/js/ui_shared.js | Bank filter, AJAX reinitialization and synthetic mode passed | Existing sources and metric selection retained. |
| UI-11 | Recommendations | Five read-only importance stars | Completed | templates/4-recommendations/recommendations.html;static/css/ui_shared.css | Every saved value 1-5, five-star count and accessible labels passed | Weights and numerical preferences unchanged. |
| UI-12 | Recommendations | Existing questionnaire in a modal | Completed | templates/components/_preferences_dialog.html;static/js/questionnaire.js;static/js/ui_shared.js;static/js/recommendations.js;templates/4-recommendations/recommendations.html | Prepopulation, cancel, save, success toast and in-place refresh passed | Existing survey route, validation and storage reused. |
| UI-13 | Recommendations | Single searchable Bank filter | Completed | templates/4-recommendations/recommendations.html;static/js/recommendations.js;static/js/ui_shared.js | Native form/filter regression passed | No standalone name search input remains. |
| UI-14 | Bank Profile | Searchable classification; remove separate bank search | Completed | templates/5-bankInfo/bankProfile.html;static/js/bank_profile.js | Classification directory update passed | Incoming legacy q URLs remain supported. |
| UI-15 | Bank Profile | Hide visible internal bank ID | Completed | templates/5-bankInfo/_profile_panel.html | Visible eyebrow check passed | Canonical IDs remain in internal routes/forms. |
| UI-16 | Nearby Banks | Single-input locality search | Completed | templates/5-bankInfo/nearbyBanks.html;static/js/nearby_banks.js;static/js/ui_shared.js | Locality selection and synchronization passed | Both existing locality selectors use the shared control. |
| UI-17 | Nearby Banks | Single-input Bank search | Completed | templates/5-bankInfo/nearbyBanks.html;static/js/nearby_banks.js;static/js/ui_shared.js | Leaflet, location methods and GPS privacy checks passed | No separate branch-search input remains; map/core logic unchanged. |
| UI-18 | Profile | Secure persistent profile-picture upload | Completed | app.py;account_profile.py;modules.py;profile_images.py;requirements.txt;templates/6-general/profile.html;static/js/profile.js;static/css/ui_shared.css | 91 isolated upload/security checks and 14 desktop/mobile preview/persistence checks passed | Private storage explicitly approved by user on 2026-11-28; existing column reused; seven existing placeholder values preserved. |
| UI-19 | Profile | Existing questionnaire in the shared modal | Completed | templates/6-general/profile.html;templates/components/_preferences_dialog.html;static/js/questionnaire.js;static/js/ui_shared.js | Save, in-place card refresh and cross-screen synchronization passed | No duplicate questionnaire or new backend endpoint. |
| UI-20 | How It Works | Consistent Soft UI cards | Completed | static/css/ui_shared.css | Responsive layouts and screenshot review passed | Existing explanatory material retained. |
| UI-21 | How It Works | Four individual feature cards | Completed | templates/6-general/how_it_works.html;static/css/ui_shared.css | Four-card content/count and responsive checks passed | Accurate evidence-qualified descriptions and existing icons. |
| UI-22 | How It Works / Login | Transfer getting-started guidance to Quick Tour | Completed | templates/6-general/how_it_works.html;static/js/quick_tour.js | Old section removed; tour content verified | Account, questionnaire, exploration and matching instructions preserved. |
| UI-23 | Login | Public nine-step Quick Tour | Completed | templates/auth/login.html;templates/components/_quick_tour.html;static/js/quick_tour.js | Next/Previous/Skip/Finish, responsive layout and Chrome/Edge checks passed | No protected-page requests or account-data access. |
| UI-24 | All specified selection fields | Single reusable accessible combobox | Completed | static/js/ui_shared.js;static/css/ui_shared.css | Keyboard/mouse, no results, scroll height, selected values, disabled options and refresh passed | Nine rendered selects across the eight requested contexts; the locality context already has two forms. |
| UI-25 | Backend and data | Preserve core behavior and live data | Completed | database/enhancements/ui_consistency_update/integrity_summary.json | 43 object row/schema fingerprints match; engine and geography regressions passed | Dataset investigation separately documents concurrent external folder changes; no data was imported or released. |
| UI-26 | All affected screens | Functional, security and responsive regression | Completed | database/enhancements/ui_consistency_update/scripts | 110 functional, 244 Edge, 25 Chrome, 18 engine and 29 geography checks passed | Actual branch/research population remains limited by existing verified-data availability. |

Machine-readable version: [REQUIREMENTS_CHECKLIST.csv](REQUIREMENTS_CHECKLIST.csv). No UI requirement is marked completed solely from source inspection.

## C. File modification report

25 existing source/configuration files modified; eight application files added; zero application files removed. Existing component _header.html/_header.css/_sidebar.html/_sidebar.css and recommendation/ranking/calculation/data adapters remain byte-identical.

| File | Change | What changed and why |
| --- | --- | --- |
| .gitignore | Modified | Exclude the approved private profile-picture storage directory from source tracking. |
| account_profile.py | Modified | Read the existing photo key and integrate validated uploads with the existing account lock, transaction and rollback cleanup. |
| app.py | Modified | Configure approved private image storage and apply the bounded multipart request limit only to Profile POST requests. |
| modules.py | Modified | Pass the owned upload to account saving and add an authenticated owner-only image response route; no schema change. |
| profile_images.py | Added | Validate supported image contents, byte/pixel limits and animation; strip metadata, resize and store opaque owner-scoped WebP images atomically. |
| requirements.txt | Modified | Declare the already installed Pillow 12.2.0 dependency required for server-side image validation and normalization. |
| static/css/ui_shared.css | Added | Shared palette, typography, natural shell scrolling, white cards, comboboxes, toasts, stars and responsive dialogs. |
| static/js/analytics.js | Modified | Remove obsolete standalone-search filtering and refresh shared comboboxes after AJAX updates. |
| static/js/auth.js | Modified | Move the existing questionnaire wizard into a reusable initializer without changing password or authentication handling. |
| static/js/bank_profile.js | Modified | Remove dependencies on the deleted search input, preserve legacy q URLs, and use shared flash toasts. |
| static/js/comparison.js | Modified | Refresh enhanced native selects after comparison updates and show mutation feedback through shared toasts. |
| static/js/dashboard.js | Modified | Remove obsolete quick-comparison initialization while retaining bookmark protection and cache refresh. |
| static/js/nearby_banks.js | Modified | Remove standalone-search dependencies and keep locality, bank, reset and map controls synchronized. |
| static/js/profile.js | Modified | Preserve existing profile/password flows, add validated local image preview and multipart profile submission, and show shared success/error toasts. |
| static/js/questionnaire.js | Added | Reusable version of the existing wizard, used both on survey and in the shared dialog. |
| static/js/quick_tour.js | Added | Nine instructional steps without protected-page navigation or account requests. |
| static/js/recommendations.js | Modified | Remove obsolete standalone-search code, refresh shared controls and reuse result rendering after preference saves. |
| static/js/ui_shared.js | Added | Dependency-free accessible comboboxes, transient toasts and existing-survey modal integration. |
| templates/1-dashboard/dashboard.html | Modified | Remove only the Quick Bank Comparison section. |
| templates/2-comparison/comparison.html | Modified | Enhance bank selects, align identity/badge headers and remove the duplicate saved-comparison list. |
| templates/3-analytics/analytics.html | Modified | Replace separate bank search plus dropdown with a single enhanced native select. |
| templates/4-recommendations/recommendations.html | Modified | Display saved importance as five stars, open questionnaire modally and enhance the Bank filter. |
| templates/5-bankInfo/_profile_panel.html | Modified | Remove the visible internal bank identifier without changing internal IDs. |
| templates/5-bankInfo/bankProfile.html | Modified | Remove separate search and enhance the existing classification selector. |
| templates/5-bankInfo/nearbyBanks.html | Modified | Remove standalone locality/branch searches and enhance the existing bank and locality selectors. |
| templates/6-general/how_it_works.html | Modified | Retain four feature cards with precise descriptions and move the getting-started guide into the tour. |
| templates/6-general/profile.html | Modified | Open the shared preference dialog and add current/default profile picture, multipart upload and preview controls to existing Edit Profile. |
| templates/auth/base_auth.html | Modified | Load shared UI resources and render Flask flashes outside the authentication card. |
| templates/auth/login.html | Modified | Add public Quick Tour controls while retaining every existing login navigation/action. |
| templates/base.html | Modified | Load shared resources, provide common toast/dialog outlets and replace stale default brand labels with SatisBank. |
| templates/components/_preferences_dialog.html | Added | One accessible parent dialog for both Profile and Recommendations, reusing server questionnaire markup. |
| templates/components/_quick_tour.html | Added | Public guided-tour dialog and controls. |
| templates/components/_toasts.html | Added | One escaped Flask flash outlet with severity, icon and dismiss control. |

[FILE_MODIFICATION_REPORT.csv](FILE_MODIFICATION_REPORT.csv) contains every before/after source checksum. Supporting reports, scripts, snapshots and isolated fictional screenshots are inventoried in ARTIFACT_INVENTORY.csv. Plain source backups are under before/; the app.py source backup is separately encrypted with Windows CurrentUser DPAPI at .local-backups/ui_consistency_update/app_before_photo.dpapi and was round-trip verified without exposing values.

## D. Testing and validation

| Suite | Passed | Failed | Result |
| --- | --- | --- | --- |
| Functional/security integration | 110 | 0 | PASS |
| Edge interactions and responsive pages | 244 | 0 | PASS |
| Chrome targeted responsive/interaction checks | 25 | 0 | PASS |
| Profile image validation/security/storage | 91 | 0 | PASS |
| Profile image preview/persistence browser | 14 | 0 | PASS |
| Legal/standalone questionnaire responsive | 24 | 0 | PASS |
| Template/JS/Python syntax and source encoding | 82 | 0 | PASS |
| Recommendation engine scenarios | 18 | 0 | PASS |
| Nearby geography/filter scenarios | 29 | 0 | PASS |

The 110 functional checks include the existing authentication integration suite (one full-flow test), covering registration, login, logout, guest access, onboarding and recovery behavior in an isolated environment. [TEST_RESULTS.csv](TEST_RESULTS.csv) lists expected/actual/pass results for every assertion record; detailed original JSON results and the recommendation unittest output are retained. The engine result represents 18 distinct existing scenarios.

Edge covered 1366x900, 768x1024 and 390x844; Chrome additionally exercised long-name three-bank results, modal bounds, keyboard behavior and a 390x420 short viewport. Actual mouse/keyboard selection, no-results feedback, duplicate prevention, AJAX reloads, saving comparisons, preference saving/cancellation, cross-screen synchronization, profile editing, geolocation privacy, toast stacking/dismissal and the public tour were exercised. Additional legal and standalone-questionnaire responsive tests passed.

All account/data-changing tests used disposable databases and fictional accounts. Image tests used temporary private directories. Browser profiles and servers were temporary. Test databases were dropped after execution; no live accounts, preferences, bookmarks or photos were altered by testing. Source unit fixtures never become application evidence.

Initial diagnostic outputs are retained as browser_initial_results.json, chrome_initial_results.json and profile_picture_initial_results.json. Harness corrections enabled the CDP Page error hook, waited for full navigation, matched existing flash wording, measured actual mobile scroll displacement, closed test response file handles, and respected the existing no-store middleware and legacy default-photo value. All final reruns passed; initial harness failures are not concealed as application success. The disposable cloning harness also batches inserts and resolves view dependencies.

External HTTPS was blocked in isolated browser runs. Existing local logos/Leaflet assets were exercised; live CDN font delivery and online OSM tile availability are external dependencies and were not claimed as newly verified. Empty operational/research datasets remain honest unavailable states. No human usability study or banking-data verification was conducted.

### Screenshots

- [1366_dashboard.png](screenshots/1366_dashboard.png) - isolated fictional test session.
- [1366_recommendations.png](screenshots/1366_recommendations.png) - isolated fictional test session.
- [390_comparison.png](screenshots/390_comparison.png) - isolated fictional test session.
- [390_comparison_results.png](screenshots/390_comparison_results.png) - isolated fictional test session.
- [390_login_quick_tour.png](screenshots/390_login_quick_tour.png) - isolated fictional test session.
- [390_preferences_modal.png](screenshots/390_preferences_modal.png) - isolated fictional test session.
- [390_profile.png](screenshots/390_profile.png) - isolated fictional test session.
- [390_profile_picture.png](screenshots/390_profile_picture.png) - isolated fictional test session.
- [768_nearby-banks.png](screenshots/768_nearby-banks.png) - isolated fictional test session.

## E. Issues and remaining tasks

No unresolved UI implementation or approval blocker remains. The existing absence of released bank operation/branch/research evidence still limits populated banking charts, map branches and recommendations; no values were invented to fill them. The persistent notification schema remains under its earlier separate approval process.

The separate dataset investigation is complete at [DATASET_FOLDER_COMPARISON_REPORT.md](../../dataset_folder_investigation/DATASET_FOLDER_COMPARISON_REPORT.md). It documents the original folder disappearance, byte-identical mirror, two structurally changed workbooks, 20 new supplements, source-registry matches, raw sentiment duplicates and a recommended official baseline. No dataset was renamed, merged, imported, released or overwritten. Future source designation/path/import work requires separate approval.

### Local startup and rollback

Use the normal local command python app.py from New_Satisbank (http://127.0.0.1:5000). Restart an already running Flask process after Python changes. No listener on ports 5000/5001 was present at the process check; no existing user process was stopped, no persistent server was created, and no cloud deployment occurred. The default private directory is created only for a real authorized upload. Ensure it is writable by the local application account; dependency installation was unnecessary on this machine.

For rollback, restore only the 25 changed source/config files from their matching backups; app.py requires decrypting its own pre-change DPAPI source backup as the same Windows user. Remove only the eight listed new application files after confirming no subsequent edits depend on them. Keep audit artifacts and all datasets. Do not roll back or delete user photos/records created after release. No schema rollback exists because the schema was unchanged. A later import/source-folder change is outside this UI rollback.

## F. System integrity confirmation

Both before/after snapshots contain 43 live database tables/views with identical schema and whole-object row fingerprints. Live counts remain seven users, two preference records, two saved banks and one saved comparison. Database writes/schema changes by this implementation: zero; test writes were confined to disposable databases.

The recommendation engine/configuration, onboarding questionnaire definitions/validation, satisfaction calculations, ranking methods, data retrieval functions and authentication backend (auth.py) remain unchanged. The only backend changes are the explicitly approved profile-picture configuration, owner-specific image retrieval and optional upload handling in the existing profile flow.

The full filesystem comparison accounts for 25 authorized existing-file edits, eight added application files, authorized documentation/source backups and separately observed external additions. All 145 former datasets_Updated paths have identical counterparts in datasets_updated_1; 452 non-cache source files were verified unchanged through the independent investigation. Office owner lock files were preserved and not treated as datasets. This report does not claim that the entire working directory had zero changes while concurrent external activity occurred.

See [INTEGRITY_REPORT.md](INTEGRITY_REPORT.md), integrity_before.json, integrity_after.json, integrity_summary.json and the separate dataset integrity CSV for detailed evidence.
