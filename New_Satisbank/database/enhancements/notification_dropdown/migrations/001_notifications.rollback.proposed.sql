-- PROPOSED ONLY. Stop notification-enabled traffic first and preserve legitimate notification history.
-- This removes notification history; apply only with explicit rollback authorization and a verified backup.
-- Disable SATISBANK_NOTIFICATIONS_ENABLED before rollback. No existing user/banking table is changed.
DROP TABLE notifications;
