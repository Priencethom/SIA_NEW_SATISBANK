# Schema assessment and isolated DDL validation

Live satisbank_new contained43tables/views and no notification/equivalent storage. users.id is signedINT(11), so notifications.user_id is compatible signedINT. Existing records/constraints are preserved.

The proposed table has BIGINT UNSIGNED notification_id; owner/type/title/message/endpoint-name/event-key/read/timestamps. PRIMARY KEY, owner FK with cascade-on-account-deletion, unique(user_id,event_key), owner+read+id and owner+id indexes support bounded retrieval and global unread counts. Event keys use ASCII binary comparison; generated account-update UUID keys contain no private values. Checks enforce Boolean read state and its timestamp consistency. UTC timestamps are supplied by UTC_TIMESTAMP(6), independent of connection timezone.

[Proposed DDL](migrations/001_notifications.proposed.sql); [proposed rollback](migrations/001_notifications.rollback.proposed.sql). These were executed only inside a unique satisbank_rp_test_* disposable restore, then dropped. [Actual schema checks](validation/schema_results.json): 7 passed / 0 failed. No default IF NOT EXISTS overwrite/backfill or automatic startup DDL is used.

Only this one new table and its included indexes/constraints are proposed for current account notifications. No recommendation-state or release-event table is included. Those two source adapters remain pending rather than borrowing import metadata or fabricating notifications.

Live migration/activation requires explicit approval under Task2§26 and a fresh verified protected backup. After approval, validate absence of a conflicting table, preserve any legitimate later rows, apply only this DDL, verify all existing record/schema hashes, enable the explicit flag, and run post-deployment read-only/live guard checks with mutation testing confined to isolated accounts/databases.
