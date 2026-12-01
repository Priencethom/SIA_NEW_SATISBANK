# Application rollback instructions

Completed 2026-11-28 (Asia/Taipei).

No live schema/data migration was made. Rollback is application-only.

1. Stop only positively identified local SatisBank Flask listeners on the chosen port; leave the database service and unrelated applications running.
2. In the original Windows user context, import scripts/snapshot_profile.py and call snapshot.unpack() to verify/decrypt the protected backup. Do not print/export its SQL or private contents.
3. Restore only the six modified application paths in modified_file_inventory.csv from the backup's application mapping (base64 decode). Merge carefully if legitimate later code changes exist.
4. Remove only the two new application paths in the inventory after verifying each resolved absolute target stays inside New_Satisbank. Retain this report directory, baseline and protected backup for audit.
5. Restart the local app and validate database/dataset fingerprints. Run necessary tests only in a disposable restore.

Do not restore pre-change SQL over the live database: it is unnecessary and could erase later legitimate account/preference/bookmark changes. Do not reset/recreate any database or expose .local-backups.
