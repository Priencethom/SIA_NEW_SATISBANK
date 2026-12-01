# Task 2 — Notification dropdown UI/UX and functional integration

Review checkpoint:2026-11-28 (Asia/Taipei). Authorized application implementation and isolated validation are ready. **The live notification table has not been created and persistence remains disabled pending explicit schema approval.** Five actual account-event sources are implemented; two banking-evidence sources remain pending reliable event tracking and eligible evidence. This report does not claim those pending features are active.

## Resume assessment and scope

The previous Task2 turn stopped at inspection. No partial Task2 implementation/table existed, so the existing header component was enhanced without restarting Task1. The approved sidebar SHA-256 still equals2e0ecb5fa5f2fdd718db35d3c854e349c5f7d07ca01011aa9330040de6c0f8e3. The original43-object live DB had no notification table/equivalent store. A new protected pre-edit backup and independent baseline were captured before application changes.

Primary files: [_header.html](../../../templates/components/_header.html) and [_header.css](../../../static/css/components/_header.css). No separate notification screen, sidebar item or new app/framework was introduced.

## All15 requirements

| No. | Requirement | Implementation | Current status |
|---|---|---|---|
| 1 | Bell icon | Original icon,40px size/placement, native click/keyboard, expanded/focus state. | Ready; live UI |
| 2 | Unread counter | Actual global owner count, hidden at0,99+ above99; refreshed after actions/new retrieval and reload. | Tested in isolation; live schema approval |
| 3 | Dropdown panel | White400px Soft UI, fixed overlay anchored to bell; flips above when below cannot fit, no header resizing. | Ready; live UI |
| 4 | All/Unread filters | Owner-filtered server pages, immediate in-panel updates, no read mutation. | Tested in isolation; live schema approval |
| 5 | Notification icon | Existing Remix icons by actual event type in raised soft-blue container. | Tested in isolation; live schema approval |
| 6 | Title | Stored event-specific generic text, rendered with textContent. | Tested in isolation; live schema approval |
| 7 | Description | Actual persisted event message, no unnecessary private values. | Tested in isolation; live schema approval |
| 8 | Date/time | MariaDB UTC_TIMESTAMP(6), ISO UTC response; readable relative/local Asia/Manila full label. | Tested in isolation; live schema approval |
| 9 | Read/unread indicators | Explicit Read/Unread words, dot and distinct white/light-blue surfaces. | Tested in isolation; live schema approval |
| 10 | Mark individual read | CSRF POST, owner-scoped/idempotent actual read_at, count refresh, allowlisted destination. | Tested in isolation; live schema approval |
| 11 | Mark all read | CSRF POST for all owner unread, preserves earlier timestamps and all records. | Tested in isolation; live schema approval |
| 12 | Scrollable list | 400px maximum internal list, fixed header/filters,20record pages, Load more, older unread accessible. | Tested in isolation; live schema approval |
| 13 | Empty/loading/error | Actual empty, caught-up, loading, retry and guest sign-in states; pending storage is an error, never fake empty. | Ready; tested live guest + isolated states |
| 14 | System navigation | Only generated allowlisted existing destinations after successful POST; invalid stored destination can be marked without navigation. | Tested in isolation; live schema approval |
| 15 | Automatic generation | Five transaction-bound account event hooks. New-bank and banking-release generators deliberately blocked without reliable adapters. | Five ready pending schema; two pending tracking/evidence |

The bell, title, header88px height, responsive spacing, avatar/name and existing profile shortcut are preserved. The supplied component has a Profile link, not a separate profile dropdown controller; that link and its markup remain exact. No new sidebar toggle or profile behavior was invented. Notification handling no longer steals Escape focus when closed; Escape dismisses an open panel even after focus moves outside it.

## Seven event types

| Type | Actual trigger | Deduplication | Destination | Status |
|---|---|---|---|---|
| Welcome | Successful new registration; queue before the account transaction commits | welcome:v1 unique per user | Dashboard | Implemented/tested; pending live schema. No backfill/login event. |
| Onboarding Completed | First successful saved completion of the existing questionnaire | onboarding_completed:v1 unique per user | Recommendations | Implemented/tested; pending live schema. |
| Banking Preferences Updated | Actual change to normalized saved answers; checkbox order ignored | Server UUID after user-row lock/change comparison | Profile | Implemented/tested; pending live schema. |
| Profile Updated | Actual supported personal-field change after existing validation/row lock | Server UUID; unchanged retries skipped | Profile | Implemented/tested; pending live schema. |
| Password Changed | Successful Account Settings password change after existing checks | Server UUID; failed/same-password requests skipped | Profile | Implemented/tested; pending live schema. |
| New Bank Recommendations | Requires a trustworthy per-user previous eligible-bank baseline/version and actual newly eligible matches | Not implemented without approved persistent tracking | Recommendations | Pending reliable event tracking and genuine eligible evidence; explicitly blocked. |
| Banking Information Updated | Requires an approved operational-release event/version and user-interest relevance | Not implemented from CSV/staging/import edits | Relevant Bank Profile | Pending reliable release events and genuine eligible evidence; explicitly blocked. |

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
| Event/schema/security API suite (security27 and schema7 are subsets) | 71 passed / 0 failed | [Actual results](validation/functional_results.json) |
| Responsive browser, persistent read and interaction suite | 334 passed / 0 failed | [Actual results](validation/browser_results.json) |
| Preserved account/authentication/recommendation regression suite | 53 passed / 0 failed | [Actual results](validation/regression_cases.json) |
| Existing pure recommendation tests (also in regression suite) | 18 passed / 0 failed | [Actual results](validation/engine_results.json) |
| Existing encoding/template tests | 4 passed / 0 failed | [Actual results](validation/encoding_results.json) |
| Current local startup/assets/guest access | 10 passed / 0 failed | [Actual results](validation/local_results.json) |
| Live DB/source preservation and reconciled dataset content | 1784 passed / 0 failed | [Actual results](validation/integrity_after.json) |

Security27 and schema7 are subsets of the71-check functional suite. The53-regression suite includes18pure engine tests, so these are not independent totals. Engine/config source remains byte-identical.

Browsers: Edg/158.0.4370.45 and Chrome/158.0.8127.37. Both tested at1920×1080,1366×768,1280×720,768×1024,390×844,360×800. Browser334checks include real isolated persistent actions/navigation/count/reload,99+, pagination, old unread access, scroll, loading/error/retry, empty/caught-up states, glyphs, safe text rendering, Escape from inside/outside focus, Tab and exact stable header geometry.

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
