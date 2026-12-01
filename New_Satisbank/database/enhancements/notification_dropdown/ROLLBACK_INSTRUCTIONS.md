# Rollback and deployment boundary

No live migration has been applied, so current rollback is application-only.

1. Preserve legitimate later user edits. In the original Windows context, import scripts/snapshot_notifications.py and call snapshot.unpack() to verify/decrypt the protected pre-edit backup; never print/export private SQL or contents.
2. Restore only the six modified application paths in modified_file_inventory.csv from the backup application mapping; verify original hashes.
3. Remove only the three listed new application files if no later dependency needs them, after checking resolved paths stay inside New_Satisbank. Restart only identified local Flask instances.
4. Leave the user's confirmed reorganized datasets at their current paths. Do not restore their old ZIP/path layout or overwrite data.
5. Do not restore historical SQL over live users/preferences/banking records.

After a future explicitly approved schema deployment, disable the notification feature and quiesce writes first. Preserve legitimate notification history with an authorized protected backup before executing the separate proposed DROP TABLE rollback; it deletes notification history and requires rollback authorization. No existing users/banking tables need schema rollback.

Deployment itself is pending explicit approval, fresh pre-deployment backup/checks, one-table migration, explicit SATISBANK_NOTIFICATIONS_ENABLED=1 activation/restart and post-deployment validation. Never enable missing storage or apply DDL automatically. Keep the pre-edit protected backup and all reports for audit.
