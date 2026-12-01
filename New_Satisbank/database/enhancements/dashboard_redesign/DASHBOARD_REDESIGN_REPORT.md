# SatisBank 2.0 — Dashboard Redesign Report

Date: 27 November 2026 (Asia/Taipei)  
Scope: separately authorized Dashboard content enhancement. Completed; no Phase 9 subphase started.

The Dashboard now provides all eleven approved sections in a responsive Soft UI layout. The existing header, sidebar, navigation, logo, application shell, authentication, onboarding, Registration/Profile enhancement and recommendation algorithm are preserved.

## Implemented requirements

| # | Requirement | Implementation and current behavior |
|---|---|---|
| 1 | Welcome and headline | First name retrieved from the authenticated account in MariaDB; guest greeting when appropriate. |
| 2 | Overall customer satisfaction | Scale-aware, sample-weighted research card; currently an unavailable dash. |
| 3 | Service quality | Separate verified research card; no onboarding importance values reused. |
| 4 | Trust | Separate verified trust/security research card. |
| 5 | Digital banking | Separate verified digital banking research card. |
| 6 | Customer loyalty | Separate verified loyalty research card. |
| 7 | Top banks and rankings | Up to five top bank cards and ten ranking rows; canonical identities, existing logo assets and consistent competition ranks. Empty state today. |
| 8 | Personalized recommendations | Up to three results from the unchanged Phase 7 engine, match and coverage labels, matching explanations, profile links and CSRF-protected Save Bank forms. |
| 9 | Quick comparison | Three native, keyboard-accessible selections; third optional. Duplicate selections disabled; two distinct banks required; redirects canonical IDs to the existing Comparison route. |
| 10 | Digital banking performance | Accessible horizontal native meter chart, scale labels, samples and research links for up to ten eligible banks. No empty zero-value chart. |
| 11 | Satisfaction insights | Highest/lowest available dimension findings only for compatible research contexts; honest empty state today. No invented feedback or claims. |

Personal information, full questionnaire answers, importance breakdowns and detailed comparison results no longer occupy the Dashboard. Their existing destination pages remain functional.

## Design and layout

The seven rows are welcome; five satisfaction cards; top banks alongside digital performance; recommendations; quick comparison; ranking table; research insights. Five rating columns appear on sufficiently wide screens; tablet cards use three columns; mobile cards use two, with the final card spanning the row. Larger sections stack on narrow screens, and the ranking table scrolls inside its own container.

Only the Dashboard content subtree defines the new design variables. Raised surfaces, restrained outer shadows, inset controls, rounded corners and pressed button states follow the existing login/registration Soft UI reference. There are no new dependencies.

Actual authentication palette reused:
- Primary: #075cff
- Secondary: #073283
- Accent reference: #99bdff
- Background: #e9eef6
- Card surface: #f0f4fa
- Heading/body text: #102442
- Muted text: #556984
- Neutral rule: #ccd7e7
- Shadow: #b7c2d1
- Highlight: #ffffff

Text labels accompany values and states. Keyboard focus remains visible. Native selects provide keyboard navigation and type-ahead without a new dropdown library. Native meter elements expose values and scales to assistive technology; textual labels and source links remain available without a canvas/chart dependency. There was no active chart library in the inspected module templates.

## Backend integration

The existing Dashboard route still uses the connection factory and a repeatable-read consistent snapshot. It retrieves saved preferences through module_data.user_preferences and calls the existing shared recommend service once. The original 70% coverage threshold, scoring configuration and additional evidence gates are unchanged.

The new dashboard_data.py reads the existing satisfaction service and operational release-bank retrieval, then prepares presentation values. It is not a recommendation algorithm. Existing canonical bank IDs drive comparisons, profiles, saves and logo resolution. Supported classification labels come only from eligible released bank identities.

Ratings require matching measurement scope, verified in-date evidence, safe source links, comparable instrument/population/period/scale, positive integer sample counts and released current bank operation evidence. Missing, invalid, synthetic, conflicting and incompatible measurements are excluded. Overall satisfaction is never invented by averaging other dimensions.

Details are in DASHBOARD_LAYOUT.md, including the future research retrieval contract.

## Validation results

| Suite | Passed | Failed |
|---|---:|---:|
| Functional and evidence assertions | 79 | 0 |
| Original authentication, Registration/Profile and Phase 7 regression cases | 53 | 0 |
| Empty-data Dashboard browser assertions | 57 | 0 |
| Fictional populated Dashboard browser assertions | 57 | 0 |
| Integrity and shell preservation assertions | 41 | 0 |

Five matched viewport sizes: 1920×1080, 1366×768, 768×1024, 390×844 and 360×800. Before screenshots and empty/populated after screenshots are supplied. Populated screenshots use explicitly fictional in-memory measurements; they are layout test evidence, not released research.

Browser checks cover layout/overflow, five-card layout, native-select focus, notifications/Escape, sidebar toggles, duplicate prevention, comparison enablement and two-/three-bank redirection. Functional checks cover all sections, greeting/account synchronization and HTML escaping, scale/evidence gates, tie behavior, limits, logo/fallback retrieval, private data omission, Save Bank CSRF, preference update synchronization, guest access, database errors and existing module routes.

All account changes occur in a uniquely named disposable database restored from the protected backup; it is dropped afterward. Regression definitions are loaded unchanged from their existing files. The historical profile suite's import path is redirected in memory to the current application; historical reports are never overwritten. Authentication recovery tests initialize their demonstration-only configuration in a fresh subprocess, not the live server.

Microsoft Edge used a fresh temporary profile. External HTTPS fonts and Remix Icon resources were blocked during reproducible browser captures; screenshots therefore omit those external glyphs. Existing library references remain unchanged. This was an Edge responsive/functional check, not a new claim of testing other browsers or a full assistive-technology audit.

## Header, sidebar and existing files

The header/sidebar HTML and CSS, base templates, global/shared styles and shared JavaScript have unchanged hashes. At all five sizes their rendered markup, geometry, computed appearance and interior screenshot pixels match the baseline exactly. Notification and submenu controls pass before/after interaction checks.

The original Dashboard template contained a leading mis-encoded marker outside its inherited layout. It is retained because removing it changed the surrounding shell's measured position. Correcting that inherited artifact would require a separately scoped shell/layout change; no global compensation was introduced.

Exactly three existing application files changed:
- modules.py
- templates/1-dashboard/dashboard.html
- static/css/1-dashboard/dashboard.css

Two application files were added:
- dashboard_data.py
- static/js/dashboard.js

See modified_file_inventory.csv for before/after hashes. Supporting scripts, screenshots and documentation are confined to this enhancement directory; the protected backup is under .local-backups/dashboard_redesign/.

## Database and file integrity

Protected pre-enhancement backup: .local-backups/dashboard_redesign/pre_redesign.dpapi. Its checksum and successful DPAPI decryption were verified. It contains private recovery material and must not be distributed externally.

All database object definitions, normalized schemas and record hashes match the new pre-enhancement baseline exactly. Counts remain seven users, two preference records, one saved bank and 49 canonical bank identities. There are zero operational/released banks. No schema change, live data insertion, synthetic research promotion or password change occurred.

Original/cleaned datasets, all images/logos, Phase 9 research files, prior enhancement evidence and existing review ZIP archives retain their baseline hashes.

One operational exception is recorded in validation/runtime_log_exception.json: the previously running local server appended request/error activity to its existing registration_profile local_server.stderr.log. A prefix SHA-256 match proves that its baseline content was preserved and only bytes were appended. This is runtime activity, separate from historical research/validation evidence. The original log was retained. New runtime logs are in this Dashboard directory.

## Local running application

The current checkout is running at http://127.0.0.1:5001/dashboard. A guest-only HTTP smoke check returns 200 and confirms all eleven sections. That check stores cookies only in memory and creates no user/preference/banking records.

The previous fixed port 5000 returned a legacy login response that did not match the tested checkout. The Dashboard launcher uses port 5001 to provide an independently verified address. The cause of the legacy port response was not assumed. Only identified SatisBank launcher processes were reloaded.

To start later from the New_Satisbank root:
    python database/enhancements/dashboard_redesign/scripts/serve_dashboard.py --port 5001

## Current data limits and completion

No verified customer satisfaction fact table exists in the approved schema. The existing satisfaction retrieval service deliberately returns no records. Therefore live ratings, rankings, digital charts and satisfaction insights remain empty. Eligible recommendation results also remain unavailable while release data is empty.

The populated presentation is implemented and tested against the shared measurement contract. When a future authorized research retrieval implementation supplies eligible measurements through module_data.satisfaction, the Dashboard will consume them on request without hardcoded datasets or a separate UI algorithm. This enhancement does not create that missing research table, approve data or bypass the operational release process.

All eleven interface requirements are implemented. Existing users, preferences, banking records, branding and recommendation functionality are preserved. No fabricated live data or unrelated redesign was introduced.

Rollback instructions are in ROLLBACK.md. Work stops at this Dashboard enhancement; further Phase 9 work requires approval.
