# Application-only rollback

No live schema or data migration was performed; do not restore SQL over the live DB.

1. Stop only positively identified SatisBank local Flask listeners on the intended ports, preserving MariaDB and unrelated processes.
2. In the original Windows user context, import scripts/snapshot_help.py and call snapshot.unpack() to verify/decrypt the protected backup. Never print/export its SQL or private contents.
3. Restore only the three modified application paths in modified_file_inventory.csv by base64 decoding the backup application mapping. Check for legitimate later user changes first and merge when needed.
4. Remove only the two new application paths in the inventory after verifying their resolved absolute paths stay within New_Satisbank and checking later dependencies.
5. Verify before hashes for restored files and restart the local app. The original /help-support route remains available; no DB rollback is necessary.
6. Retain the enhancement reports/baseline/protected backup for audit; rerun relevant read-only checks and use isolated DBs for mutation tests.

Do not remove unrelated files, reset/recreate the database, restore old users/preferences/bookmarks or overwrite datasets. A SQL restore could erase legitimate later additions and is unnecessary for this enhancement.
