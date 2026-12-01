# Application-only rollback

No live schema/data change was made; do not restore SQL over the live database.

1. Stop only positively identified local SatisBank Flask listeners on the intended ports. Leave MariaDB and unrelated applications running.
2. In the original Windows user context, import scripts/snapshot_how.py and call snapshot.unpack() to checksum/decrypt the pre-edit protected backup. Do not print/export its private contents or SQL.
3. Restore only the three paths in modified_file_inventory.csv from the backup application mapping by base64 decoding their bytes. Check for legitimate later edits first; merge instead of overwriting later user work.
4. Verify restored bytes match each before_sha256 in the inventory. No new application file needs removal.
5. Restart the normal local Flask app and check login/How It Works. Retain this report directory, baseline and protected backup for audit.

Do not reset/recreate the database, restore pre-edit records, delete datasets, alter schemas or remove unrelated files. A database rollback could erase legitimate later users/preferences/bookmarks and is unnecessary here. The protected backup is private and must not be placed in an external review package.
