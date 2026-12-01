"""Documentation generated from completed Profile validation and metadata-only integrity results."""
import csv,json
from pathlib import Path
OUT=Path(__file__).resolve().parents[1];APP=OUT.parents[2]
def read(name):return json.loads((OUT/"validation"/name).read_text(encoding="utf-8"))
def doc(name,title,body):(OUT/name).write_text("# "+title+"\n\nCompleted 2026-11-28 (Asia/Taipei).\n\n"+body.strip()+"\n",encoding="utf-8")
groups=[("Account / password / onboarding functional checks","functional_results.json"),
("Responsive Chrome and Edge","after_browser.json"),("Real browser dialogs, saves and original wizard","browser_interactions.json"),
("Account/auth/engine regressions with documented requirement alignment","regression_cases.json"),
("Original encoding/template tests","encoding_results.json"),("Localhost, syntax and artifact checks","supplemental_results.json"),
("Live record/schema/source preservation","integrity_after.json")]
table="| Validation | Passed | Failed | Actual result |\n|---|---:|---:|---|\n"
for label,name in groups:
    r=read(name);assert r["failed"]==0,(name,r["failed"])
    table+=f"| {label} | {r['passed']} | {r['failed']} | [JSON](validation/{name}) |\n"
with (OUT/"modified_file_inventory.csv").open(encoding="utf-8") as f:inventory=list(csv.DictReader(f))
filetable="| Live application path | Change | Purpose |\n|---|---|---|\n"+"\n".join(f"| [{r['path']}](../../../{r['path']}) | {r['status']} | {r['reason']} |" for r in inventory)
counts=read("integrity_after.json")["counts"]
requirements=[
("Profile headline","Complete; My Profile and exact requested description supplied to the existing header; no duplicate headline."),
("Profile initials avatar","Complete; Unicode initials from actual full name, regenerated after update; no image upload/API."),
("Full name","Complete; current account whitelist read and validated existing update function."),
("Email address","Complete; normalization/uniqueness and current-password confirmation for login-email changes."),
("Address","Complete; existing nullable VARCHAR(255), Address not provided for NULL; no geolocation inference."),
("Personal Information","Complete; own name/email/address; responsive two-column layout with full-width address."),
("Edit Profile","Complete; white native modal, prefill, validation, pending lock and server-confirmed refresh."),
("Client type","Complete; actual existing/prospective answer, readable label and missing state."),
("Current banks","Complete; multiple canonical readable names, Other and retained legacy answers; prospective exact state."),
("Preferred banking services","Complete; existing taxonomy, multiple/Other/Not sure yet and legacy selections."),
("Important banking factors","Complete; selected existing factors only; no new choices/weights."),
("Service Quality Importance","Complete; saved 1-5 value and proportional royal-blue bar; missing N/A."),
("Trust and Security Importance","Complete; saved 1-5 value and proportional royal-blue bar; missing N/A."),
("Digital Banking Importance","Complete; saved 1-5 value and proportional royal-blue bar; missing N/A."),
("Preferred banking access","Complete; existing selections and No specific preference exclusivity retained."),
("Last updated preferences","Complete; actual existing timestamp, epoch-based UTC+08:00 display; no current-date fallback."),
("Update Onboarding Questionnaire","Complete; original eight questions prefilled; review/save return to Profile through a whitelist."),
("Account Settings","Complete; compact Password and Security item only."),
("Change Password","Complete; existing current-password verification, policy, secure hashing and session renewal reused."),
("Show/hide password","Complete; independent three Change Password controls and email-verification control; reset on close."),
("Form validation/feedback","Complete; server/HTML validation, associated field errors, exact success/failure text, no password refill.")]
reqtable="| # | Requirement | Status |\n|---:|---|---|\n"+"\n".join(f"| {i} | {name} | {status} |" for i,(name,status) in enumerate(requirements,1))
limitations="""The Profile displays personal banking importance, not bank satisfaction or performance. Updating preferences does not guarantee recommendations while verified bank evidence is insufficient; the scoring engine/configuration are unchanged.

Historical missing addresses remain NULL when left unchanged; a supplied address follows the original registration validation rules. Unsupported legacy selections remain in the database/history. Unknown internal canonical IDs are shown as unresolved selection labels in Profile rather than guessed bank/service names. Missing ratings are N/A with no artificial zero bar; missing timestamps are Date unavailable.

Dialogs/password visibility need JavaScript. The existing server profile update endpoint and questionnaire remain in place. Native HTML dialogs follow the application's current Bookmarks modal pattern, with no new Bootstrap JS dependency. Page-specific CSS provides the existing responsive grid/Soft UI conventions.

Responsive testing uses installed desktop Edge/Chrome and viewport emulation, not physical phone or Safari/Firefox certification. Repeatable test browsers block external HTTPS, including the application's existing remote Remix font, so offline captures may omit icon glyphs. The same existing icon library/assets are reused; no new library or paid service was added.

After a local Flask restart, users may need to sign in again when the existing configuration generates a fresh signing key. No real password or account was changed by validation."""
doc("ACCOUNT_INTEGRATION_REPORT.md","User account integration","""The existing public_account, save_personal, change_password, password_matches and renew_session services remain authoritative. The public account query exposes only own id/name/email/address/creation metadata to the view, never stored credentials. Account selection always comes from the signed-in session.

Edit Profile normalizes name/email and follows original registration validation, supports Unicode letters, spaces, hyphens and apostrophes, enforces case-insensitive email uniqueness and verifies the current password before changing login email. Successful name/email edits update the existing session account label; Profile's AJAX response refreshes the existing header label as data only, without changing its markup/style.

Minimal account-service change: locked_account now retrieves existing address, and save_personal allows blank address to remain NULL only when the existing address is NULL. Existing non-NULL addresses still follow required-address validation. Registration rules remain unchanged. Email/password changes preserve the original session-version rotation policy and remember-session behavior.

All live account records and addresses are unchanged by this enhancement. Positive tests use disposable accounts and verify actual persistence, logout/login, old/new email/password authentication, other-session invalidation and rollback.

[Functional results](validation/functional_results.json), [browser actions](validation/browser_interactions.json), [source integrity](validation/integrity_after.json).""")
doc("ONBOARDING_PREFERENCE_INTEGRATION_REPORT.md","Onboarding preference integration","""Profile reuses module_data.user_preferences / get_user_preferences and the existing canonical catalogs, compatibility normalization, display labels, legacy archive and JSON structure. No second preference store, question set or taxonomy was introduced.

All eight answers are mapped: client type; current banks; services; banking factors; service-quality importance; trust/security importance; digital-banking importance; access. Only selected answers appear. Multiple banks/services, manually entered Other values, Not sure yet, No specific preference and historical selections are retained. Prospective users see Not Currently a Bank Client.

The only questionnaire HTML edit is one conditional Cancel and Return to Profile link. The original questionnaire JS/CSS, all eight questions, conditional controls, exclusive choices and review UI are unchanged. GET/edit/cancel never writes preferences. Explicit valid Save updates the existing unique per-user record, then returns to Profile if the previously validated destination was profile. Existing Dashboard/Recommendations return behavior is preserved.

The return destination whitelist is empty/default, recommendations or profile; external paths, protocol-relative destinations and repeated return values are rejected. Destination mapping always uses known url_for endpoints. Submitted account IDs are rejected, and the session owns all preference changes.

Profile timestamp uses UNIX_TIMESTAMP(updated_at) from the same existing row and formats UTC+08:00. No account registration date or current date is substituted. Importance bars are value/5*100, accessible/read-only, exactly three dimensions; missing means N/A.

[Functional preference/legacy/read-only checks](validation/functional_results.json), [original wizard browser tests](validation/browser_interactions.json), [exact questionnaire preservation](validation/integrity_after.json).""")
doc("EDIT_PROFILE_VALIDATION_REPORT.md","Edit Profile validation","""Validated required/trimmed legitimate names, email normalization/format/uniqueness, retaining current email, verification before email changes, address length/characters, historical NULL preservation and non-NULL address requirements. Error fields preserve non-sensitive submitted values and associate messages through aria-describedby/aria-invalid. Password verification fields are never populated from responses.

The pure white modal supports prefill, Cancel, Close, Escape, native focus containment and focus restoration. Reopening after cancel restores database-backed values. A pending submission disables controls and a second request; successful updates refresh account text/initials and server-driven account name. Failures keep valid non-sensitive values and show a retryable error; no success is claimed before commit.

Actual SQL commit failure tests confirm rollback. Tampered account/role parameters, repeated single-value inputs, invalid actions and missing CSRF are rejected. The original profile endpoint is reused.
[Route/transaction tests](validation/functional_results.json), [real browser forms](validation/browser_interactions.json).""")
doc("CHANGE_PASSWORD_VALIDATION_REPORT.md","Change Password validation","""The separate white modal contains Current Password, New Password and Confirm New Password. Each has an independent accessible visibility button. Default/closed/completed values are empty and hidden; toggles preserve values while the dialog is open and reset on close.

Server checks current password, required fields, existing 15-256 character policy, predictable values, matching confirmation and current-password reuse. The original change_password function/hash verification/generation and session-renewal functions are structurally unchanged. The UI displays this same policy; no new complexity/scoring policy was invented.

Tests confirm invalid changes retain the old hash, valid changes produce a verifiable secure hash, old credentials fail, new credentials work and other sessions are invalidated. Forced commit failure rolls back the update. Cancel/close never submits a change. Profile GET cannot change a password.

[Actual functional checks](validation/functional_results.json), [independent visibility and actual browser update](validation/browser_interactions.json).""")
doc("PASSWORD_SECURITY_VALIDATION.md","Password security and artifact handling","""Existing Werkzeug hashing/verification is reused; the new Profile UI never reads stored password values. The public account whitelist and embedded JSON contain only own name/email/address, not credentials or hash fields. Current-password verification is required for password changes and login-email changes.

Passwords are not placed in localStorage/sessionStorage, URLs, console logs, screenshots or validation JSON. Test credentials are generated in memory; filled/revealed password states are checked by booleans and not captured as screenshots. After requests/close, sensitive fields reset to hidden/empty. Error responses never refill them.

Validation reports contain aggregate outcomes and hashes of entire DB records/objects, not credential hashes or private user rows. Protected pre-change backup contents remain encrypted outside the report directory. Artifact scanning found no stored credential hash values in validation text/JSON.

The historical regression source is preserved. Its old public test constants are not live credentials; no real account password is modified or exported. Real-record integrity is checked separately against the protected baseline.
[Password cases](validation/functional_results.json), [browser checks](validation/browser_interactions.json), [artifact checks](validation/supplemental_results.json).""")
doc("CROSS_SCREEN_INTEGRATION_REPORT.md","Cross-screen integration validation","""Registration remains unchanged and Profile reads the same registered name/email/address. Existing login authenticates the updated verified login email and password. Dashboard retrieves the current full name for its dynamic greeting. Current Profile account label data updates from the server response using the unchanged shared header component.

The existing questionnaire edits the same preference row. Profile, Dashboard, Recommendations and Comparison consume the same latest reader/engine inputs; scoring/weights/thresholds are unchanged. The original wizard's conditional/exclusive/review/save flow works in Edge and Chrome and returns to Profile after explicit saving. Abandoning edits preserves prior preferences.

Bookmarks and saved comparisons are independent and preserved. All Bookmarks, Nearby, Bank Profile, Dashboard, Comparison, Analytics and Recommendations design/source files remain unchanged. No real-time service, WebSocket, new table or separate identity store was added.

[Actual browser greeting/wizard checks](validation/browser_interactions.json), [reader/engine integration](validation/functional_results.json), [regressions](validation/regression_cases.json), [preservation](validation/integrity_after.json).""")
doc("ACCOUNT_OWNERSHIP_VALIDATION.md","Account ownership validation","""Authenticated session ID owns account retrieval, updates, password changes and questionnaire writes. Guest/anonymous requests follow the original login guard; incomplete onboarding still follows the existing survey guard.

New Profile/survey target-account parameters (user_id, owner_id, id, user, role) are explicitly rejected rather than used or silently accepted. No user can select another account by query/form. This is stricter than the historical Profile behavior, which securely ignored target fields; two legacy regression expectations were deliberately replaced to verify the new explicit rejection contract. Original historical files are not modified.

Existing CSRF, session-version checks, parameterized SQL, safe HTML/JSON output, row locking, current-password confirmation, uniqueness and transaction rollback remain intact. No account or preference deletion feature was added.

[Ownership/CSRF/escape/rollback cases](validation/functional_results.json), [updated security regressions](validation/regression_cases.json).""")
doc("SCHEMA_INSPECTION_REPORT.md","Schema inspection and migration decision","""The existing users.address VARCHAR(255) NULL is present and reused. users and user_preferences already provide account/credential fields, email uniqueness, unique preference ownership, JSON answers and updated_at timestamp.

**No schema change is required, proposed or executed.** No new address column, table, index, preference record store or password field was created. The previous authorized address migration and registration/Profile deployment report were reviewed and retained unchanged.

[schema_inspection.json](schema_inspection.json) contains field/index metadata, aggregate counts and source-reference hashes only. It contains no account rows, passwords or credential hash values.""")
doc("FUNCTIONAL_TEST_REPORT.md","Functional and regression test results",table+"""

Actual named check outcomes are retained in JSON; regression/encoding console results are in [regression_output.txt](validation/regression_output.txt) and [encoding_output.txt](validation/encoding_output.txt). Historical before captures passed 60 checks and remain separate.

Regression accounting is explicit: 49 original tests run unchanged, two existing display assertions use the new mandated Address not provided / Not Currently a Bank Client text, and two historical ignore-target tests are replaced with explicit tampered-account rejection tests. The suite still has 53 checks, including unchanged authentication and Phase 7 engine scenarios. Historical regression source files and reports are preserved.

Data-modifying validation is exclusively in unique satisbank_rp_test_ disposable restores with temporary accounts; cleanup drops the restore in finally. Credential values stay in process memory and are not printed/captured. Live endpoint smoke checks use only anonymous login redirects and static GETs; no live test account is inserted.

No required functional test is blocked by pending schema approval or missing persistence functionality. Physical-device coverage and existing external icon-font availability remain documented limits.""")
doc("RESPONSIVE_BROWSER_REPORT.md","Responsive browser validation","""Required sizes: 1920x1080, 1366x768, 768x1024, 390x844 and 360x800. Installed Edge and Chrome are tested with fresh profiles and isolated existing/prospective account records.

93 screenshots: 30 before; 60 after complete/edit/password states; three detailed Personal Information / Banking Preferences / Account Settings captures. All screenshots use fictional test accounts. After full-page images include an isolated-test footer. Dialog/password screenshots always have empty password fields.

Desktop overview is horizontal, Personal Information has two columns/full-width address, preferences use wrapping tags and three importance columns. Tablet adjusts columns; mobile stacks fields/tags/actions and importance bars. Native white modals fit the available width, scroll vertically if needed, trap focus and support Escape. Long name/email/address cases pass at all five sizes. No horizontal overflow was found.

[400 responsive checks](validation/after_browser.json), [61 real browser checks](validation/browser_interactions.json), [actual browser versions/local origins](validation/supplemental_results.json), [screenshot inventory](screenshot_inventory.csv).
Existing remote icon font is blocked in repeatable offline browser captures; the application still reuses the existing Remix library. No physical phone, Safari or Firefox certification is claimed.""")
doc("HEADER_SIDEBAR_PRESERVATION_REPORT.md","Header and sidebar preservation","""All shared header/sidebar templates, styles, logo and navigation arrangement retain exact original hashes. Shared base/module templates and scripts are unchanged.

Thirty matched Edge viewport/client/dialog states compare header and sidebar DOM/styles/geometry: sixty comparisons pass after normalizing only the requested My Profile title/description. The longer required description may wrap naturally; actual before/after dimensions are recorded, with scrollbar width adaptation explicitly allowed. No pixel-identity claim is made.

After an account-name edit, Profile updates only the existing server-rendered header name text as account data. No component markup/style, icon, avatar image or dropdown/notification behavior was redesigned. Existing notification handlers remain untouched.
[Actual comparisons](validation/header_sidebar_preservation.json), [mandatory source checks](validation/integrity_after.json).""")
doc("DATABASE_DATASET_INTEGRITY_REPORT.md","Database, dataset and application integrity",f"""A fresh protected pre-change backup was created and checksum/decryption verified at .local-backups/profile_redesign/pre_redesign.dpapi. The independent [integrity_baseline.json](integrity_baseline.json) remains unchanged.

Every live record/schema fingerprint matches the fresh baseline. Preserved aggregate counts: users={counts['users']}, preferences={counts['user_preferences']}, saved banks={counts['sb_saved_banks']}, saved comparisons={counts['sb_saved_comparisons']}. The fresh baseline includes legitimate records added since earlier enhancements; this Profile work preserves them. No live password, name, address, preference, saved record or bank fact was changed during testing.

All original/cleaned datasets, bank logos, Phase 9 research, review archives and historical enhancement artifacts remain byte-identical. Six existing application files changed and two were added, exactly as [modified_file_inventory.csv](modified_file_inventory.csv) enumerates. No unexpected integrity exception exists; [runtime_log_exceptions.json](validation/runtime_log_exceptions.json) records any reviewed log activity.

The original password hashing/change/session functions, registration validation, unrelated route handlers and all other module designs have exact source/AST preservation checks. [156 actual checks](validation/integrity_after.json) contain aggregate record hashes/counts only; no credential hashes or real private rows are exported.""")
doc("SOURCE_FILE_REFERENCES.md","Modified and new application references",filetable+"\n\nApplication code remains in its normal project paths. The [inventory](modified_file_inventory.csv) provides exact before/after SHA-256, byte sizes and reasons. This report directory contains documentation, references and validation artifacts, not a duplicate application or decrypted backup.")
doc("LIMITATIONS.md","Scope and verification limits",limitations)
doc("ROLLBACK_INSTRUCTIONS.md","Application rollback instructions","""No live schema/data migration was made. Rollback is application-only.

1. Stop only positively identified local SatisBank Flask listeners on the chosen port; leave the database service and unrelated applications running.
2. In the original Windows user context, import scripts/snapshot_profile.py and call snapshot.unpack() to verify/decrypt the protected backup. Do not print/export its SQL or private contents.
3. Restore only the six modified application paths in modified_file_inventory.csv from the backup's application mapping (base64 decode). Merge carefully if legitimate later code changes exist.
4. Remove only the two new application paths in the inventory after verifying each resolved absolute target stays inside New_Satisbank. Retain this report directory, baseline and protected backup for audit.
5. Restart the local app and validate database/dataset fingerprints. Run necessary tests only in a disposable restore.

Do not restore pre-change SQL over the live database: it is unnecessary and could erase later legitimate account/preference/bookmark changes. Do not reset/recreate any database or expose .local-backups.""")
doc("LOCAL_STARTUP_VALIDATION_GUIDE.md","Local startup and validation","""Existing local Flask processes were refreshed only after verifying exact SatisBank app/launcher paths on loopback ports 5000/5001; see [local_refresh.json](validation/local_refresh.json).

From New_Satisbank with existing XAMPP MariaDB/local configuration:
python database/enhancements/profile_redesign/scripts/serve_profile.py --port 5000
Open http://localhost:5000/login and use the unchanged Profile sidebar link. The content headline is My Profile. Port 5001 is also refreshed. Normal app.py startup uses the same source. Existing session policy may require sign-in again after restart.

Useful validation commands:
python database/enhancements/profile_redesign/scripts/functional_tests.py
python database/enhancements/profile_redesign/scripts/browser_interactions.py
python database/enhancements/profile_redesign/scripts/run_regressions.py
python database/enhancements/profile_redesign/scripts/capture_profile.py after
python database/enhancements/profile_redesign/scripts/supplemental_checks.py
python database/enhancements/profile_redesign/scripts/verify_integrity.py
python database/enhancements/profile_redesign/scripts/verify_deliverables.py

Do not recapture the original baseline or overwrite before evidence. apply_integration.py/adapt_regressions.py are guarded one-time preparation records, not repeated deployment commands. Mutation tests enforce unique disposable databases and temporary accounts; no fixture belongs in the live database. Supplemental checks expect the refreshed local ports and use only anonymous/static live GETs.

No new runtime dependency, paid API, cloud host, external identity/avatar/address service or second database server is required. Browser testing uses the existing websocket-client/BeautifulSoup4 tooling and installed Edge/Chrome.""")
doc("PROFILE_REDESIGN_REPORT.md","SatisBank 2.0 Profile UI/UX redesign and functional integration",f"""The authorized Profile enhancement is complete and validated. No schema change was needed or applied. No further Phase 9 subphase or unrelated enhancement was started.

## All 21 requirements

{reqtable}

## Design and implementation

Main/overview/personal/preferences/settings/dialog cards are pure white #FFFFFF with soft raised shadows, rounded 16px surfaces and recessed input fields. Royal blue #0052CC, canvas #F4F6FA, slate #102442/#556984, teal #0F766E, success #16A34A and error #DC2626 match the established Bank Profile/Soft UI palette. Existing font family, compact spacing and Remix icons are reused.

The overview shows actual account name/email/client type and a 76px initials circle (64px mobile). Initials are the uppercase first alphabetic character of each of the first two whitespace-separated name parts; a one-part name has one initial, and a missing name uses ?. Thus Juan Dela Cruz is JD and Alex is A. Unicode letters are supported. Changes regenerate the avatar from the saved name.

Personal Information uses desktop name/email columns with full-width address and mobile stacking. Banking Preferences shows all eight existing answers, multiple/Other/exclusive/legacy choices, exactly three readonly importance bars and actual last-update time. The indicators use value/5*100 and never convert missing values to zero. Account Settings has only password management.

Edit/Profile password dialogs use the existing secure endpoint and account services, with independent visibility, client/server validation, associated field errors, focus/escape handling, duplicate-submission locks and actual commit feedback. Missing historical addresses remain NULL if left unchanged; no address is fabricated or used for geolocation.

Update Onboarding Questionnaire opens the original populated survey, retains its conditional choices/review flow, updates the existing row only on explicit valid save and returns safely to Profile. The only questionnaire HTML addition is a conditional cancel/return link.

## Security and cross-screen behavior

Current-password verification is mandatory for password/login-email changes. Existing secure hashing, session-version invalidation, remember-session policy and CSRF are preserved. New Profile and questionnaire target-account fields are rejected; the session owns all reads/updates. Credentials are never rendered, logged or stored in browser storage. Failed writes roll back; password inputs are empty after server responses/close.

The updated name appears in Profile and the existing server-driven account label/greeting. New login email/password work through existing login. Profile, Dashboard, Recommendations and Comparison share the same preference reader and unchanged recommendation engine. No availability guarantee is made for recommendations with insufficient verified evidence.

## Actual validation

{table}

93 fictional-account before/after/detail screenshots cover existing/prospective states, both dialogs, desktop/tablet/mobile and all required sizes. Actual cases, versions and results are retained under validation/. Regression alignment is transparent: 49 unchanged original tests, two mandated display-text adjustments and two stricter tampered-owner rejection cases; historical test sources remain unchanged.

## Modified and added application files

Six existing paths changed; two were added. Exact hashes/sizes/reasons appear in [modified_file_inventory.csv](modified_file_inventory.csv).

{filetable}

## Preservation and schema outcome

No migration, new address column, account/preference duplication or live test mutation occurred. The fresh baseline's {counts['users']} users, {counts['user_preferences']} preference records, {counts['sb_saved_banks']} saved banks and {counts['sb_saved_comparisons']} saved comparisons remain unchanged. All addresses/passwords, original datasets, banking records/logos and Phase 9 evidence retain exact fingerprints.

Shared header/sidebar/base/module source is unchanged. Sixty matched shell comparisons pass with only required page-copy wrapping accounted for. Other module designs and source files are preserved. Existing registration validation, password update implementation, questionnaire questions/JS/CSS and recommendation methodology remain unchanged.

## Remaining limits

{limitations}

## Review evidence

- [Account integration](ACCOUNT_INTEGRATION_REPORT.md), [onboarding integration](ONBOARDING_PREFERENCE_INTEGRATION_REPORT.md), [schema decision](SCHEMA_INSPECTION_REPORT.md).
- [Edit validation](EDIT_PROFILE_VALIDATION_REPORT.md), [password validation](CHANGE_PASSWORD_VALIDATION_REPORT.md), [password security](PASSWORD_SECURITY_VALIDATION.md), [ownership](ACCOUNT_OWNERSHIP_VALIDATION.md).
- [Cross-screen integration](CROSS_SCREEN_INTEGRATION_REPORT.md), [functional results](FUNCTIONAL_TEST_REPORT.md), [responsive browser report](RESPONSIVE_BROWSER_REPORT.md).
- [Header/sidebar preservation](HEADER_SIDEBAR_PRESERVATION_REPORT.md), [database/dataset integrity](DATABASE_DATASET_INTEGRITY_REPORT.md), [source references](SOURCE_FILE_REFERENCES.md), [screenshot inventory](screenshot_inventory.csv).
- [Local startup/validation](LOCAL_STARTUP_VALIDATION_GUIDE.md), [rollback](ROLLBACK_INSTRUCTIONS.md), [all deliverables](DELIVERABLES_INDEX.md).

No unresolved implementation defect remains in the tested scope. Stop here for user review and approval before further work.""")
shots=sorted((OUT/"screenshots").rglob("*.png"))
with (OUT/"screenshot_inventory.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.writer(f);w.writerow(["relative_path","bytes","scope"])
    for p in shots:w.writerow([p.relative_to(OUT).as_posix(),p.stat().st_size,"Isolated fictional account only; password fields empty; no real private records."])
doc("DELIVERABLES_INDEX.md","Required deliverables index","""1. PROFILE_REDESIGN_REPORT.md.
2. modified_file_inventory.csv and SOURCE_FILE_REFERENCES.md.
3. screenshots/before/ and screenshots/after/ matched sizes/states.
4. after/*complete.png.
5. after/personal_1366.png.
6. after/preferences_1366.png.
7. after/settings_1366.png.
8. after/*edit.png.
9. after/*password.png, with empty password fields only.
10. after/*existing*complete.png.
11. after/*prospective*complete.png.
12-14. Screenshot filenames contain 1920, 1366, 768, 390 and 360; all files in screenshot_inventory.csv.
15. ACCOUNT_INTEGRATION_REPORT.md.
16. ONBOARDING_PREFERENCE_INTEGRATION_REPORT.md.
17. EDIT_PROFILE_VALIDATION_REPORT.md and actual functional/browser JSON.
18. CHANGE_PASSWORD_VALIDATION_REPORT.md and actual functional/browser JSON.
19. PASSWORD_SECURITY_VALIDATION.md.
20. CROSS_SCREEN_INTEGRATION_REPORT.md.
21. ACCOUNT_OWNERSHIP_VALIDATION.md.
22. FUNCTIONAL_TEST_REPORT.md and actual validation output/JSON.
23. RESPONSIVE_BROWSER_REPORT.md and browser output/JSON.
24. HEADER_SIDEBAR_PRESERVATION_REPORT.md and validation/header_sidebar_preservation.json.
25. DATABASE_DATASET_INTEGRITY_REPORT.md, integrity_baseline.json and validation/integrity_after.json.
26. ROLLBACK_INSTRUCTIONS.md.

Additional: metadata-only schema_inspection.json, LIMITATIONS.md, LOCAL_STARTUP_VALIDATION_GUIDE.md and executable validation scripts. No protected backup contents, credential values or real private account rows are exported into this directory.""")
print("Profile documentation complete;",len(inventory),"application paths;",len(shots),"screenshots")
