# Rollback instructions

Completed 2026-11-28 (Asia/Taipei).

No live schema/data migration was made; rollback requires application files only.

1. Stop the local Nearby launcher after verifying its exact script path/port.
2. In the original Windows user context, load scripts/snapshot_nearby.py and call snapshot.unpack(). This verifies the protected backup SHA-256 and decrypts it; do not print or export its SQL/private contents.
3. Restore only the five paths marked modified in modified_file_inventory.csv from the backup's application mapping (base64 decode). Do not restore unrelated previously completed modules or database SQL.
4. Remove only the twelve added application paths listed in the inventory after confirming each resolved path remains inside New_Satisbank. The vendor directory is new to this enhancement. Retain this report directory, baseline and protected backup for audit.
5. Restart app.py or the chosen local launcher. Run preserved encoding/regression checks in disposable restores and verify live DB/dataset fingerprints against integrity_baseline.json.

Never overwrite the current database with the pre-enhancement SQL: it is unnecessary and could erase legitimate later additions. Do not delete .local-backups or expose the DPAPI payload. If rollback occurs after unrelated application changes, merge the five file restorations carefully instead of replacing subsequent work.
