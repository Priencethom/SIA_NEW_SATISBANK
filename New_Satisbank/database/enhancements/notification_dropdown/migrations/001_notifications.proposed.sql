-- PROPOSED ONLY. Explicit user approval and a fresh protected backup required before live use.
-- users.id is signed INT(11). No historical notification backfill is performed.
CREATE TABLE notifications (
    notification_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    user_id INT NOT NULL,
    notification_type VARCHAR(50) NOT NULL,
    title VARCHAR(150) NOT NULL,
    message TEXT NOT NULL,
    target_route VARCHAR(255) NULL,
    event_key VARCHAR(191) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
    is_read TINYINT(1) NOT NULL DEFAULT 0,
    created_at DATETIME(6) NOT NULL,
    read_at DATETIME(6) NULL,
    PRIMARY KEY (notification_id),
    UNIQUE KEY uq_notifications_user_event (user_id,event_key),
    KEY ix_notifications_user_unread (user_id,is_read,notification_id),
    KEY ix_notifications_user_recent (user_id,notification_id),
    CONSTRAINT fk_notifications_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT ck_notifications_read_boolean CHECK (is_read IN (0,1)),
    CONSTRAINT ck_notifications_read_time CHECK (
        (is_read=0 AND read_at IS NULL) OR (is_read=1 AND read_at IS NOT NULL)
    )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
