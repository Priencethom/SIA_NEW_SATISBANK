# Recommendations rollback

No live schema, dataset or record change was made; do not restore or recreate the live database.

The protected independent baseline is integrity_baseline.json. The pre-enhancement DPAPI backup is .local-backups/recommendations_redesign/pre_redesign.dpapi. Its checksum/decryption were verified. Keep that private recovery material local; never print its SQL or account records.

If rollback is separately authorized:

1. Stop only verified intended-checkout local listeners.
2. Verify the backup checksum and current source hashes. Preserve legitimate later edits instead of overwriting them blindly.
3. Restore exactly the four modified application files from the backup application entries: modules.py, auth.py, templates/4-recommendations/recommendations.html and static/css/4-recommendations/recommendations.css. Do not restore SQL or other templates.
4. Remove only the three new application files listed in modified_file_inventory.csv after checking each resolved path stays inside New_Satisbank and still matches this enhancement's hash: recommendations_data.py, static/js/recommendations.js and the scoped Recommendations Bootstrap grid.
5. Retain all review documentation/baselines. Use a verified generic app.py launcher for the restored application, since the new Recommendations launcher asserts the redesigned marker.
6. Run authentication/onboarding/recommendation tests on an isolated restore, guest-only local page checks, and database/schema/dataset/header/sidebar preservation checks.
7. Preserve all current live users, preferences, saved banks/comparisons, logos and legitimate later changes. Never roll them back for this source-only enhancement.

No rollback was executed during implementation.
