# Analytics rollback

No live schema or record change was made, so database rollback is unnecessary. Do not restore or recreate the live database.

The verified protected pre-enhancement backup is .local-backups/analytics_redesign/pre_redesign.dpapi. It contains private recovery material and must remain local, protected and excluded from external review packages. Its checksum is in integrity_baseline.json; snapshot_analytics.snapshot.unpack() verifies the checksum and DPAPI decryption under the original Windows identity. Never print its SQL, account records or file contents to public logs.

If rollback is separately authorized:

1. Stop only the verified intended local app listeners, preserving other projects.
2. Verify the protected backup hash and current app inventory.
3. Restore exactly modules.py, templates/3-analytics/analytics.html and static/css/3-analytics/analytics.css from the backup's application entries. Do not restore any SQL or other application files.
4. Remove only the five added application paths listed as new in modified_file_inventory.csv, after resolving each path inside the New_Satisbank project root and verifying it still matches this enhancement's recorded hash. Preserve later legitimate changes rather than overwriting them.
5. Retain this report, baseline and validation evidence. Restore the previous local launcher only after Analytics imports are removed; a generic app.py launcher is sufficient for the rolled-back app.
6. Recheck login, survey, Dashboard, Bank Profile, Comparison and Recommendations on an isolated test database, then perform guest-only local HTTP checks.
7. Confirm live database fingerprints/schema, original datasets, logos and research evidence still match the baseline (or separately documented legitimate later changes).

Restoring the old template also restores its leading BOM and former limited Analytics interface. Removing that old BOM as a follow-up would require recording an intentional file difference. No rollback was executed during this enhancement.
