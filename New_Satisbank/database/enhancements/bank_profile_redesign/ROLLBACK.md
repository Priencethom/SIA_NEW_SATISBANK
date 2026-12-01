# Bank Profile code-only rollback

No schema or live data change was made. Do not restore an old database over live data; that would risk losing legitimate later user activity.

1. Stop only an identified launcher process for the intended SatisBank checkout.
2. Verify .local-backups/bank_profile_redesign/pre_redesign.dpapi against integrity_baseline.json.
3. Under the same Windows account, use snapshot_bank_profile.snapshot.unpack() to decrypt the recovery snapshot in memory. Never print or export its private SQL/account payload.
4. Restore only the original bytes of these three application entries from the backup's base64 application mapping:
   - modules.py
   - templates/5-bankInfo/bankProfile.html
   - static/css/5-bankInfo/bankProfile.css
5. Remove only the newly added application files if no later work depends on them:
   - bank_profile_data.py
   - templates/5-bankInfo/_profile_panel.html
   - static/css/5-bankInfo/bootstrap-grid.scoped.css
   - static/js/bank_profile.js
6. Verify the three restored files against baseline hashes and confirm the live DB still matches its applicable current integrity baseline.
7. Restart the intended checkout and verify the original Bank Profile and existing modules.

If subsequent changes exist, merge a scoped reversal instead of overwriting those changes. Retain the new reports/screenshots as audit evidence.

Do not restore/change the header, sidebar, Dashboard, authentication, profile enhancement, onboarding, recommendation engine, datasets, canonical identity records, bank logos or Phase 9 research. None were changed by this enhancement.

No database rollback is necessary. Never truncate append-only runtime logs to manufacture an old fingerprint match.
