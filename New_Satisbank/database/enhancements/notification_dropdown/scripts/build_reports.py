"""Public review packet from actual test artifacts; excludes credentials and private account records."""
import sys,json,csv,ast,hashlib
from pathlib import Path
from PIL import Image
from snapshot_notifications import APP,OUT
V=OUT/"validation"
def read(n):return json.loads((V/n).read_text(encoding="utf-8"))
def save(n,t):(OUT/n).write_text(t.strip()+"\n",encoding="utf-8")
def result(n):
    d=read(n);return f"{d['passed']} passed / {d['failed']} failed"
integrity=read("integrity_after.json");browser=read("browser_results.json")
tests={
"Event/schema/security API suite (security27 and schema7 are subsets)":"functional_results.json",
"Responsive browser, persistent read and interaction suite":"browser_results.json",
"Preserved account/authentication/recommendation regression suite":"regression_cases.json",
"Existing pure recommendation tests (also in regression suite)":"engine_results.json",
"Existing encoding/template tests":"encoding_results.json",
"Current local startup/assets/guest access":"local_results.json",
"Live DB/source preservation and reconciled dataset content":"integrity_after.json"}
testrows="\n".join(f"| {n} | {result(p)} | [Actual results](validation/{p}) |" for n,p in tests.items())
requirements=[
("Bell icon","Original icon,40px size/placement, native click/keyboard, expanded/focus state.","Ready; live UI"),
("Unread counter","Actual global owner count, hidden at0,99+ above99; refreshed after actions/new retrieval and reload.","Tested in isolation; live schema approval"),
("Dropdown panel","White400px Soft UI, fixed overlay anchored to bell; flips above when below cannot fit, no header resizing.","Ready; live UI"),
("All/Unread filters","Owner-filtered server pages, immediate in-panel updates, no read mutation.","Tested in isolation; live schema approval"),
("Notification icon","Existing Remix icons by actual event type in raised soft-blue container.","Tested in isolation; live schema approval"),
("Title","Stored event-specific generic text, rendered with textContent.","Tested in isolation; live schema approval"),
("Description","Actual persisted event message, no unnecessary private values.","Tested in isolation; live schema approval"),
("Date/time","MariaDB UTC_TIMESTAMP(6), ISO UTC response; readable relative/local Asia/Manila full label.","Tested in isolation; live schema approval"),
("Read/unread indicators","Explicit Read/Unread words, dot and distinct white/light-blue surfaces.","Tested in isolation; live schema approval"),
("Mark individual read","CSRF POST, owner-scoped/idempotent actual read_at, count refresh, allowlisted destination.","Tested in isolation; live schema approval"),
("Mark all read","CSRF POST for all owner unread, preserves earlier timestamps and all records.","Tested in isolation; live schema approval"),
("Scrollable list","400px maximum internal list, fixed header/filters,20record pages, Load more, older unread accessible.","Tested in isolation; live schema approval"),
("Empty/loading/error","Actual empty, caught-up, loading, retry and guest sign-in states; pending storage is an error, never fake empty.","Ready; tested live guest + isolated states"),
("System navigation","Only generated allowlisted existing destinations after successful POST; invalid stored destination can be marked without navigation.","Tested in isolation; live schema approval"),
("Automatic generation","Five transaction-bound account event hooks. New-bank and banking-release generators deliberately blocked without reliable adapters.","Five ready pending schema; two pending tracking/evidence"),
]
reqrows="\n".join(f"| {i} | {n} | {d} | {s} |" for i,(n,d,s) in enumerate(requirements,1))
events=[
("Welcome","Successful new registration; queue before the account transaction commits","welcome:v1 unique per user","Dashboard","Implemented/tested; pending live schema. No backfill/login event."),
("Onboarding Completed","First successful saved completion of the existing questionnaire","onboarding_completed:v1 unique per user","Recommendations","Implemented/tested; pending live schema."),
("Banking Preferences Updated","Actual change to normalized saved answers; checkbox order ignored","Server UUID after user-row lock/change comparison","Profile","Implemented/tested; pending live schema."),
("Profile Updated","Actual supported personal-field change after existing validation/row lock","Server UUID; unchanged retries skipped","Profile","Implemented/tested; pending live schema."),
("Password Changed","Successful Account Settings password change after existing checks","Server UUID; failed/same-password requests skipped","Profile","Implemented/tested; pending live schema."),
("New Bank Recommendations","Requires a trustworthy per-user previous eligible-bank baseline/version and actual newly eligible matches","Not implemented without approved persistent tracking","Recommendations","Pending reliable event tracking and genuine eligible evidence; explicitly blocked."),
("Banking Information Updated","Requires an approved operational-release event/version and user-interest relevance","Not implemented from CSV/staging/import edits","Relevant Bank Profile","Pending reliable release events and genuine eligible evidence; explicitly blocked."),
]
eventrows="\n".join("| "+" | ".join(row)+" |" for row in events)
save("NOTIFICATION_DROPDOWN_REPORT.md",f"""
# Task 2 — Notification dropdown UI/UX and functional integration

Review checkpoint:2026-11-28 (Asia/Taipei). Authorized application implementation and isolated validation are ready. **The live notification table has not been created and persistence remains disabled pending explicit schema approval.** Five actual account-event sources are implemented; two banking-evidence sources remain pending reliable event tracking and eligible evidence. This report does not claim those pending features are active.

## Resume assessment and scope

The previous Task2 turn stopped at inspection. No partial Task2 implementation/table existed, so the existing header component was enhanced without restarting Task1. The approved sidebar SHA-256 still equals2e0ecb5fa5f2fdd718db35d3c854e349c5f7d07ca01011aa9330040de6c0f8e3. The original43-object live DB had no notification table/equivalent store. A new protected pre-edit backup and independent baseline were captured before application changes.

Primary files: [_header.html](../../../templates/components/_header.html) and [_header.css](../../../static/css/components/_header.css). No separate notification screen, sidebar item or new app/framework was introduced.

## All15 requirements

| No. | Requirement | Implementation | Current status |
|---|---|---|---|
{reqrows}

The bell, title, header88px height, responsive spacing, avatar/name and existing profile shortcut are preserved. The supplied component has a Profile link, not a separate profile dropdown controller; that link and its markup remain exact. No new sidebar toggle or profile behavior was invented. Notification handling no longer steals Escape focus when closed; Escape dismisses an open panel even after focus moves outside it.

## Seven event types

| Type | Actual trigger | Deduplication | Destination | Status |
|---|---|---|---|---|
{eventrows}

All queued account events share the existing business transaction and commit together. Event insert failure rolls back the corresponding account/preference change; existing error handling reports failure rather than success. No success event exists for failed validation or rollback. Login, page refresh and opening the list do not generate events. Existing accounts receive no historical welcome backfill.

The last two types have documented titles/icons in the registry but **no executable source adapter**. queue_event rejects them rather than generating speculative notices. Existing import batches/verification evidence are not a reliable user-relevant release event stream, and no per-user eligible-result baseline is currently persisted. See [future tracking proposal](FUTURE_EVENT_TRACKING_PROPOSAL.md). Approving the single table below does not silently authorize extra tracking schema or activate those two generators.

## UI design and behavior

Pure white #FFFFFF panel/read items; royal blue #0052CC; supporting canvas #F4F6FA; slate #1E293B/#64748B; soft-blue icons #E8F0FF; unread surface #F4F8FF; counter #DC2626; dividers #E2E8F0. Rounded16px panel, subtle outer shadows, small raised icons, compact type and visible keyboard focus match the existing White Soft UI screens.

The panel is400px on desktop and fits viewport width minus24px on narrow screens. Title/filter area stays fixed, list scrolls independently with a400px maximum and available-height cap. It opens below the existing bell where space allows; the existing mobile stacked header sits lower in the viewport, so the panel can flip above the bell to avoid clipping. This affects the overlay only; header/main positions do not move.

All/Unread are server-side filters over bounded20-row keyset pages. Global unread count covers the entire account, not the visible page. Load more exposes older entries including older unread records. Read status changes only by protected POST; opening/filtering/GET does not mark read. Records are retained and repeat read actions preserve original read_at. No automatic marking on open or deletion occurs.

User-specific events are retrieved on authenticated page load, open, filter, action, Load more or Retry. No polling, WebSocket, worker, Redis, email/SMS/push service or paid API. Guest UI requests sign-in and shows no fictional records. Disabled/missing persistence reports unavailable/retry, not fabricated notifications or a falsely empty history.

Stored timestamps are DB UTC DATETIME(6), emitted ISO UTC. Relative labels use the real creation time; full accessible title/label formats Asia/Manila, matching the Philippine project/localUTC+8 context. No fabricated dates or ratings.

## Database approval boundary

[Schema assessment](DATABASE_SCHEMA_ASSESSMENT.md), [proposed migration](migrations/001_notifications.proposed.sql), [proposed rollback](migrations/001_notifications.rollback.proposed.sql), [approval proposal](APPROVAL_PROPOSAL.md).

Proposed notifications table: BIGINT UNSIGNED PK, signed INT owner matching users.id, event type/title/message, allowlisted endpoint name, ASCII event key, read flag, created/read UTC timestamps; foreign key, unique owner/event key, unread/recent indexes and read-state checks. No existing column or index is changed. No historical notification rows or data migration/backfill are proposed. The DDL and rollback were tested only in unique disposable restores.

app.config NOTIFICATIONS_ENABLED is loaded from SATISBANK_NOTIFICATIONS_ENABLED and defaults tofalse. Live source does not create/alter tables automatically. Activation must follow explicit approval and a fresh verified protected pre-deployment backup. Disabled hooks do not insert/query the missing notification store and existing account workflows remain usable.

## Actual validation

| Suite | Final result | Artifact |
|---|---|---|
{testrows}

Security27 and schema7 are subsets of the71-check functional suite. The53-regression suite includes18pure engine tests, so these are not independent totals. Engine/config source remains byte-identical.

Browsers: {browser['versions']['edge']} and {browser['versions']['chrome']}. Both tested at1920×1080,1366×768,1280×720,768×1024,390×844,360×800. Browser334checks include real isolated persistent actions/navigation/count/reload,99+, pagination, old unread access, scroll, loading/error/retry, empty/caught-up states, glyphs, safe text rendering, Escape from inside/outside focus, Tab and exact stable header geometry.

The first backend attempt stopped before results when a direct fixture call lacked Flask application context, causing the intentionally disabled gate to skip fixture events. The fixture was corrected to use real application context. The first browser result retained309passes/13failures: the harness wrongly compared the bell's intended active background as geometry, and assumed the large fixture unread count remained107 after an earlier real read. It now checks x/y/width/height only and independently queries current test count. The corrected suite passed322checks; the final additional Escape test brings it to334passes. No application layout workaround was used to mask those harness issues.

Screenshots contain only guest or clearly fictional disposable account data. The99+ case uses105 actual successful isolated profile changes, not a hardcoded badge. XSS text mutation and artificial request latency are explicitly negative/test-only fixtures. No live fictional notification or private existing account is captured. [Screenshot inventory](screenshot_inventory.csv).

Icon captures use a test-only cache of the existing pinned Remix Icon4.6.0 assets with manifest/license. Runtime shared icon delivery remains unchanged; tests do not certify remote CDN uptime. No physical-device or screen-reader user study or production-grade security certification is claimed.

## Modified application files

Six existing files modified: app.py, auth.py, onboarding.py, account_profile.py, templates/components/_header.html and static/css/components/_header.css. Three new files: notification_service.py, notification_routes.py and static/js/notifications.js. Every change is necessary for configuration/routes, atomic actual event creation or the component UI. [Inventory/reasons/hashes](modified_file_inventory.csv).

Existing global authentication/CSRF/session validation, registration/password rules, eight-question questionnaire, module routes, recommendation engine/config, Help content and other module sources remain intact. Onboarding's existing UTF8BOM was removed while editing the transaction hook, as required for affected files; questionnaire semantics/template remain unchanged. No routine bookmark/comparison permanent event was added; existing flashes remain.

## Integrity and user-confirmed dataset exception

All43live table/view schema and record fingerprints match the fresh baseline. Seven users, two preference rows, two saved-bank rows and one legitimate existing saved comparison are preserved. No notification table or unauthorized live DDL/DML was applied. Sidebar source/HTML/logo and all unrelated original application files match.

During testing the user independently reorganized the datasets and confirmed “Yes, I reorganized the datasets.” Original datasets.zip and datasets/ paths changed; these are an explicitly reconciled user change, not Task2 output. All144 original dataset files were checksum-verified at their current reorganized paths recorded in the reconciliation artifact. Archive bytes at the removed ZIP path cannot be compared; the dataset contents can. No file was moved back or rewritten. [Reconciliation](validation/dataset_reorganization.json).

Before/after guest comparisons verify exact header, bell/profile/main geometry and unchanged title/profile/sidebar DOM at matching sizes. The notification subtree and its own intended appearance are excluded from unchanged-content assertions. The same authenticated header geometry remains stable when the panel opens. [Preservation](validation/header_sidebar_preservation.json).

The pre-edit backup remains private at .local-backups/notification_dropdown/pre_enhancement.dpapi and was checksum/decryption verified. It is not included in these documents. Existing local Flask sources were identified and refreshed on loopback5000/5001; current assets/guest guards pass without enabling live persistence or restarting the DB.

## Pending items and stop

1. Explicit approval for the tested notifications table, followed by a fresh backup, schema deployment, controlled activation and post-deployment validation.
2. Reliable per-user eligible-recommendation baseline/version tracking and an actual verified-release event source with interest relevance before the two banking-event types can activate; separate design/approval is required if additional persistent tracking is chosen.
3. Actual eligible banking/research releases remain unavailable; none were fabricated.
4. User-confirmed dataset reorganization is preserved and content-verified; old ZIP-byte/path equality is an acknowledged exception.

All currently authorized implementation/test/report work is complete at this approval boundary. [Rollback instructions](ROLLBACK_INSTRUCTIONS.md). Stop here and request schema approval; do not advance to another task or Phase9 work.
""")
save("EXISTING_IMPLEMENTATION_ASSESSMENT.md","""
# Existing notification implementation assessment

The last verified checkpoint was inspection only. There were no partial Task2 source changes, notification endpoints, persistent notification records or notification table among43live objects. Existing _header.html had one bell, an empty textual dropdown and inline click/outside/Escape handling. No actual unread count, filters, persistent state, event-generation hooks or history pagination existed. Old _header.css had duplicate260px rules, obsolete colored notification variants, a malformed padding declaration and competing narrow-screen overrides.

Task1 sidebar source matches its approved SHA-256. Header title/88px layout/responsive rules and Profile link/avatar/name are preserved; only notification markup/behavior/styles were replaced. The supplied Profile control is a shortcut link, so no unrelated dropdown implementation was added.

Existing auth CSRF uses a signed-session token for POST, and validates session version/onboarding. Users.id is signedINT(11). Registration, preferences and account changes already commit transactions; notification insertion was placed before those commits. Existing recommendation rules and release views remain unchanged.

Import/staging batches are not proof of operational release or user relevance. There is no reliable per-user saved eligible-result/version baseline, and operational/public release views are currently empty. No historical welcome or speculative bank/recommendation alert is generated.
""")
save("DATABASE_SCHEMA_ASSESSMENT.md",f"""
# Schema assessment and isolated DDL validation

Live satisbank_new contained43tables/views and no notification/equivalent storage. users.id is signedINT(11), so notifications.user_id is compatible signedINT. Existing records/constraints are preserved.

The proposed table has BIGINT UNSIGNED notification_id; owner/type/title/message/endpoint-name/event-key/read/timestamps. PRIMARY KEY, owner FK with cascade-on-account-deletion, unique(user_id,event_key), owner+read+id and owner+id indexes support bounded retrieval and global unread counts. Event keys use ASCII binary comparison; generated account-update UUID keys contain no private values. Checks enforce Boolean read state and its timestamp consistency. UTC timestamps are supplied by UTC_TIMESTAMP(6), independent of connection timezone.

[Proposed DDL](migrations/001_notifications.proposed.sql); [proposed rollback](migrations/001_notifications.rollback.proposed.sql). These were executed only inside a unique satisbank_rp_test_* disposable restore, then dropped. [Actual schema checks](validation/schema_results.json): {result('schema_results.json')}. No default IF NOT EXISTS overwrite/backfill or automatic startup DDL is used.

Only this one new table and its included indexes/constraints are proposed for current account notifications. No recommendation-state or release-event table is included. Those two source adapters remain pending rather than borrowing import metadata or fabricating notifications.

Live migration/activation requires explicit approval under Task2§26 and a fresh verified protected backup. After approval, validate absence of a conflicting table, preserve any legitimate later rows, apply only this DDL, verify all existing record/schema hashes, enable the explicit flag, and run post-deployment read-only/live guard checks with mutation testing confined to isolated accounts/databases.
""")
save("APPROVAL_PROPOSAL.md","""
# Concrete live schema approval proposal

Status: tested in isolation; NOT applied live. SATISBANK_NOTIFICATIONS_ENABLED remains unset/false.

Requested approval: create the single notifications table exactly as migrations/001_notifications.proposed.sql, including its primary key, users FK, owner/event uniqueness, read/recent indexes and read-state constraints; then enable the five tested account-event sources after a fresh verified protected backup and final baseline checks.

The table starts empty. Do not backfill welcome or other history for existing users. All existing users/addresses/password hashes/preferences/saved banks/comparisons/banking/dataset records remain intact. No engine/config or questionnaire change is proposed. Existing accounts receive only new actual successful events after approved activation.

This request does NOT include another state table, a banking-data release, promotion of evidence, new recommendations, background processing or the two pending banking-event generators. Those require trustworthy event tracking/evidence and a separately reviewed implementation.

Seven isolated schema checks,71functional checks (including27security checks),334browser checks and53preserved regression tests pass; see actual validation JSON/text and the main report. Both DDL and rollback were executed only in disposable restores. No live notification record was fabricated.

Task2§26 explicitly states: “STOP and request my approval before applying any new table, column, constraint or index to the live database.” This is the reason deployment is pending. After approval, create a new timestamped protected pre-deployment backup rather than overwriting the historical pre-edit snapshot.
""")
save("FUTURE_EVENT_TRACKING_PROPOSAL.md","""
# Pending source tracking for the two banking alerts

Neither generator is connected, and queue_event explicitly rejects these types. Static type/message/icon definitions are not notification records. No source score, bank data or release status is altered.

New Bank Recommendations needs a trustworthy persisted per-user previous eligible-bank set plus algorithm/config/input revision provenance. A future approved adapter should establish a silent initial baseline, call the unchanged engine, compare genuinely new eligible bank identities (not mere reordered scores/page filters), suppress empty/unsupported/incomplete retrieval and deduplicate a committed event/version. Existing user preference updated_at alone cannot prove that previously unavailable bank evidence became eligible, and treating every page result as new would spam users.

Banking Information Updated needs a stable operational-release event/version carrying evidence scope/effective dates and bank/service identities. A future adapter must require actual approved/current release evidence and intersect banks/services with the user's saved interests, then deduplicate the release/user key. Staging, quarantine, synthetic demos, CSV edits and import batches are insufficient. An expired fact disappearing is not a new verified release.

A lightweight future design could add explicit baseline/release-ledger persistence, or consume an existing authoritative ledger if one is later introduced. That schema/design is not included in the current single-table migration and must be separately proposed, isolated-tested and approved before live use. No background-worker/service is currently needed. Actual eligible releases are still absent, so end-to-end genuine-alert availability cannot currently be demonstrated.

This proposal documents the boundary; it does not claim those features are complete or ask permission to run an untested extra migration.
""")
save("EVENT_MAPPING.md","| Type | Trigger | Duplicate prevention | Destination | Status |\n|---|---|---|---|---|\n"+eventrows+"\n\nRoutine bank/comparison save/remove actions retain existing temporary flash messages and do not create permanent records. Demo password recovery is outside the Account Settings password-change trigger. Notifications carry fixed generic event descriptions, never addresses, emails, passwords, hashes or session data.\n")
save("FUNCTIONAL_SECURITY_VALIDATION.md",f"""
# Functional, security and regression validation

[Functional results](validation/functional_results.json): {result('functional_results.json')}. [Security subset](validation/security_results.json): {result('security_results.json')}. [Regression suite](validation/regression_cases.json): {result('regression_cases.json')}, no skips. Actual unittest text is retained.

Tests restore the verified protected baseline into unique disposable DBs. Proposed DDL is created there only. New accounts use reserved example.invalid and random throwaway secrets kept in memory. All account operations/register/survey/profile/password API paths exercise actual code; restores are dropped finally. No fictional rows enter live storage.

Checks cover one welcome, first-completion versus changed preferences, no-op/invalid submissions, generic private-data-free payload, refresh without events, unique/FK/check rules, per-user lists, safe allowlisted navigation, proper UTC times, bounded paging/global count, preserved old read timestamps, no deletion, cross-account404, invalid/SQL-injection IDs, owner/redirect tampering, missing/wrong CSRF, prohibited GET writes, no-store responses and safe missing-table/config failures.

Fault-injected notification persistence failure rolls back actual registration/profile/preference changes. Unsupported banking generators are rejected. Disabled hooks preserve existing successful account behavior. The53-case preserved regression runner retains the previous approved Profile contracts, including stricter tampered-owner rejection, and tests authentication/password/recovery/onboarding and unchanged Phase7scoring. It writes results only to this enhancement directory; older test/report sources remain unchanged.

Browser fault injection stores malicious text in one isolated test event; textContent renders it as text, no DOM image/script is created, and an unsafe stored target is not navigated. Artificial latency is test-only and verifies loading, not a performance claim. No production security certification is asserted.
""")
save("RESPONSIVE_BROWSER_REPORT.md",f"""
# Responsive and component validation

{browser['versions']['edge']} and {browser['versions']['chrome']};1920×1080,1366×768,1280×720,768×1024,390×844,360×800. Fresh temporary profiles, no user browser sessions reused. [Actual checks](validation/browser_results.json): {result('browser_results.json')}.

Real persisted isolated events drive all counts/items. Tests cover page/open retrieval, default closed/no focusable panel, viewport fit/white surfaces, exact stable header/bell/avatar/main geometry on open, actual timestamp labels, icons, explicit read words/dots, All/Unread without side effects, individual POST/navigation/persistent read_at, Mark all global count, zero badge/action disabled, caught-up state, refresh persistence, native Enter/Tab/Escape from inside/outside component and outside click.

Large history uses105actual profile updates plus registration/onboarding; global badge99+ is independent of20/40visible entries. Load more appends unique older records and list scrolls while title/filters stay fixed. Error/retry performs a real blocked/unblocked GET. A delayed actual isolated endpoint demonstrates loading. An empty account created while the feature was disabled remains empty without historical backfill. Disabled storage shows an unavailable error.

Panel overlays only:400pxdesktop, width constrained by24pxviewport margin, list maximum400px/available-height cap; it flips above the low mobile bell when needed. Header88pxheight and sidebar/main positions remain exact. No mobile header/sidebar redesign.

First harness result309/13 is retained. It compared intended bell background changes as geometry and used a stale107count after an actual prior read. Correct geometry fields/current independent DB count passed322; the additional Escape focus test yields334. Actual desktop/mobile images were visually reviewed.

Existing pinned Remix4.6.0CSS/font is cached only in test_assets with manifest/license. Normal application CDN URLs remain unchanged; remote CDN uptime is not certified. No physical-device or screen-reader study was performed.
""")
save("ROLLBACK_INSTRUCTIONS.md","""
# Rollback and deployment boundary

No live migration has been applied, so current rollback is application-only.

1. Preserve legitimate later user edits. In the original Windows context, import scripts/snapshot_notifications.py and call snapshot.unpack() to verify/decrypt the protected pre-edit backup; never print/export private SQL or contents.
2. Restore only the six modified application paths in modified_file_inventory.csv from the backup application mapping; verify original hashes.
3. Remove only the three listed new application files if no later dependency needs them, after checking resolved paths stay inside New_Satisbank. Restart only identified local Flask instances.
4. Leave the user's confirmed reorganized datasets at their current paths. Do not restore their old ZIP/path layout or overwrite data.
5. Do not restore historical SQL over live users/preferences/banking records.

After a future explicitly approved schema deployment, disable the notification feature and quiesce writes first. Preserve legitimate notification history with an authorized protected backup before executing the separate proposed DROP TABLE rollback; it deletes notification history and requires rollback authorization. No existing users/banking tables need schema rollback.

Deployment itself is pending explicit approval, fresh pre-deployment backup/checks, one-table migration, explicit SATISBANK_NOTIFICATIONS_ENABLED=1 activation/restart and post-deployment validation. Never enable missing storage or apply DDL automatically. Keep the pre-edit protected backup and all reports for audit.
""")
save("LOCAL_TESTING_AND_CONFIGURATION.md","""
# Local configuration and reproducible tests

Normal runtime uses the existing Flask/MariaDB architecture. Current live persistence is disabled: SATISBANK_NOTIFICATIONS_ENABLED is unset/false and no notifications table exists. Guests see a sign-in prompt; authenticated retrieval is unavailable pending approved storage, not fake empty history.

After explicit schema approval, create/verify a fresh protected backup, apply only the reviewed DDL, verify all pre-existing data/schema, set SATISBANK_NOTIFICATIONS_ENABLED=1 and restart the local app. This flag is deliberate activation, not permission for automatic migration. The five tested account types then queue actual future successful events. No historical welcome backfill or banking-evidence alerts occur.

Existing local ports5000/5001 serve the updated component/assets and retain guest access guards. Scoped launcher scripts/serve_notifications.py uses loopback, no debugger/reloader; refresh_local.py stops only exact recognized SatisBank sources on those ports and leaves DB/unrelated processes running.

In the original Windows user context, from New_Satisbank, run sequentially:

    python database/enhancements/notification_dropdown/scripts/functional_tests.py
    python database/enhancements/notification_dropdown/scripts/run_regressions.py
    python database/enhancements/notification_dropdown/scripts/browser_tests.py
    python database/enhancements/notification_dropdown/scripts/check_local.py
    python database/enhancements/notification_dropdown/scripts/verify_integrity.py

Mutation tests require the user-scoped protected backup and create/drop only uniquely named disposable restores; never use another elevated identity or a live DB as a fixture. Do not rerun snapshot capture or before captures against the redesigned source. Test config patches affect only their process, not the live environment. No password, hash, secret, session cookie, protected SQL or private account rows should be printed.

Keep the confirmed dataset-path reconciliation separate from Task2 edits. Future legitimate data changes require an appropriately new baseline, not rewriting this historical one. No Phase9 work, data promotion, notification screen, external service or paid/cloud deployment is needed.
""")
# Actual public screenshots; never copy private backup/SQL into review docs.
screens=[]
for p in sorted((OUT/"screenshots").rglob("*.png")):
    with Image.open(p) as im:w,h=im.size;im.verify()
    screens.append(dict(path=p.relative_to(OUT).as_posix(),width=w,height=h,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
with (OUT/"screenshot_inventory.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(screens[0]));w.writeheader();w.writerows(screens)
refs=["app.py","auth.py","onboarding.py","account_profile.py","modules.py","module_data.py","recommendation_engine.py","recommendation_config.py","notification_service.py","notification_routes.py","database/phase4/DATASET_IMPORT_REPORT.md","database/phase7/RECOMMENDATION_SYSTEM_REPORT.md","database/phase9/phase9a/final_review/PHASE9A_FINAL_REVIEW_REPORT.md","database/enhancements/profile_redesign/PROFILE_REDESIGN_REPORT.md","database/enhancements/sidebar_redesign/SIDEBAR_REDESIGN_REPORT.md"]
audit=[]
for name in refs:
    raw=(APP/name).read_bytes();d=dict(path=name,sha256=hashlib.sha256(raw).hexdigest())
    if name.endswith(".py"):d["functions"]=[dict(name=n.name,line=n.lineno) for n in ast.walk(ast.parse(raw.decode("utf-8-sig"))) if isinstance(n,ast.FunctionDef)]
    audit.append(d)
(V/"source_audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
deliverables=[
("Main report","NOTIFICATION_DROPDOWN_REPORT.md"),("Existing implementation assessment","EXISTING_IMPLEMENTATION_ASSESSMENT.md"),("Modified inventory","modified_file_inventory.csv"),
("Before/after header","screenshot_inventory.csv"),("Dropdown","screenshots/after/edge_1366_open.png"),("Unread counter","screenshots/after/counter_99_plus_1366.png"),
("All filter","screenshots/after/edge_1366_open.png"),("Unread filter","screenshots/after/unread_filter_1366.png"),("Read/unread","screenshots/after/read_unread_1366.png"),
("Empty notifications","screenshots/after/empty_notifications_1366.png"),("Empty unread","screenshots/after/empty_unread_1366.png"),
("Desktop","screenshots/after/edge_1280_open.png"),("Tablet","screenshots/after/edge_768_open.png"),("Mobile","screenshots/after/edge_360_open.png"),
("Event mapping","EVENT_MAPPING.md"),("Schema assessment","DATABASE_SCHEMA_ASSESSMENT.md"),("Proposed migration","migrations/001_notifications.proposed.sql"),("Proposed rollback","migrations/001_notifications.rollback.proposed.sql"),
("Functional results","validation/functional_results.json"),("Security results","validation/security_results.json"),("Responsive results","validation/browser_results.json"),
("Sidebar/header preservation","validation/header_sidebar_preservation.json"),("DB/dataset integrity","validation/integrity_after.json"),("Remaining limitations","FUTURE_EVENT_TRACKING_PROPOSAL.md"),("Rollback instructions","ROLLBACK_INSTRUCTIONS.md")]
save("DELIVERABLES_INDEX.md","# Notification dropdown deliverables\n\nReview checkpoint2026-11-28(Asia/Taipei). All25 requested deliverable categories are present. Persistence awaits the explicit table approval; five event sources are ready and two require reliable tracking/evidence.\n\n| No. | Deliverable | Artifact |\n|---|---|---|\n"+"\n".join(f"| {i} | {n} | [Open]({p}) |" for i,(n,p) in enumerate(deliverables,1))+"\n\n"+str(len(screens))+" readable PNGs include12original before images, both-browser closed/open screenshots at all six sizes, and filtering/read/counter/loading/error/empty/pending-schema states. No protected backup, credentials or private account rows are included. No ZIP was requested. [Approval proposal](APPROVAL_PROPOSAL.md).\n")
(V/"deliverable_paths.json").write_text(json.dumps([dict(number=i,name=n,path=p) for i,(n,p) in enumerate(deliverables,1)],indent=2),encoding="utf-8")
print("Notification reports built;",len(deliverables),"categories;",len(screens),"verified screenshots.")
