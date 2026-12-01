# Concrete live schema approval proposal

Status: tested in isolation; NOT applied live. SATISBANK_NOTIFICATIONS_ENABLED remains unset/false.

Requested approval: create the single notifications table exactly as migrations/001_notifications.proposed.sql, including its primary key, users FK, owner/event uniqueness, read/recent indexes and read-state constraints; then enable the five tested account-event sources after a fresh verified protected backup and final baseline checks.

The table starts empty. Do not backfill welcome or other history for existing users. All existing users/addresses/password hashes/preferences/saved banks/comparisons/banking/dataset records remain intact. No engine/config or questionnaire change is proposed. Existing accounts receive only new actual successful events after approved activation.

This request does NOT include another state table, a banking-data release, promotion of evidence, new recommendations, background processing or the two pending banking-event generators. Those require trustworthy event tracking/evidence and a separately reviewed implementation.

Seven isolated schema checks,71functional checks (including27security checks),334browser checks and53preserved regression tests pass; see actual validation JSON/text and the main report. Both DDL and rollback were executed only in disposable restores. No live notification record was fabricated.

Task2§26 explicitly states: “STOP and request my approval before applying any new table, column, constraint or index to the live database.” This is the reason deployment is pending. After approval, create a new timestamped protected pre-deployment backup rather than overwriting the historical pre-edit snapshot.
