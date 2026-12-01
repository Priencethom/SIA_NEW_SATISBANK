# Application rollback instructions

Completed 2026-11-28 (Asia/Taipei).

No live schema/data migration was executed. Rollback is application-only.

1. Stop only verified SatisBank Flask listeners at the selected local port; preserve the XAMPP database service.
2. In the original Windows user context, import scripts/snapshot_bookmarks.py and call snapshot.unpack(). This verifies and decrypts the protected pre-change backup. Never print/export its SQL or private contents.
3. Restore only the fifteen modified application paths in modified_file_inventory.csv from the backup application mapping (base64 decode). Merge carefully if legitimate later changes exist.
4. Remove only the four new application paths in that inventory after resolving/confirming every absolute target remains inside New_Satisbank. Retain this documentation, integrity baseline and protected backup.
5. Restart the app with its existing configuration and verify original source/database/dataset hashes. Re-run required preserved checks in an isolated database.

Do not restore pre-enhancement SQL over the live database. It is unnecessary and could erase legitimate later saved records/accounts. Do not reset/recreate the database, delete original saved records or expose .local-backups.
