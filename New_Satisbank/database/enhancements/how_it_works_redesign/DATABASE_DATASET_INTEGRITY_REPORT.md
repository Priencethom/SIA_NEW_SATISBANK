# Database, dataset and application preservation

[Fresh pre-edit baseline](integrity_baseline.json), [actual final checks](validation/integrity_after.json), [source inventory](modified_file_inventory.csv), [header/sidebar](validation/header_sidebar_preservation.json).

Final checks: 94 passed / 0 failed. The pre-edit backup is user-scoped DPAPI-protected at .local-backups/how_it_works_redesign/pre_redesign.dpapi; checksum and decryption were verified without exporting SQL, credentials or private rows.

All 43 database table/view schema hashes and record fingerprints match the fresh baseline. No object was added/removed. Accounts 7, preferences 2, saved banks 2 and saved comparisons 1 were present before and remain unchanged. The saved comparison is a legitimate existing addition already in this baseline, not a new enhancement fixture. Historical counts from older reports were not used to overwrite later data.

Live canonical bank identities 49, localities 48 and staged branch candidates 207 remain unchanged. Operational/public bank, service, product, rate, fee and confirmed-map views remain empty. Counts are aggregate audit facts, not hard-coded UI availability claims.

The 1665-file baseline detects exactly three existing application edits and no application additions. All other original files match. Original datasets, cleaned files, images/logos, all Phase 9 research and historical enhancement reports are preserved. Runtime-log exceptions are empty. All authentication, registration, onboarding, questionnaire, account_profile/profile_data, recommendation_engine/config and other module sources match exact original hashes. AST comparisons verify every other modules.py function and the How It Works decorators are unchanged.

Shared header/sidebar templates, layout/styles/JS and logo assets are byte-identical. Before/after rendered DOM/styles match after normalizing only the requested How It Works supporting description; natural wrapping and a 15px scrollbar width change are allowed, not new layout styling.

Tests requiring account fixtures used unique disposable restores from the verified backup. Fixtures used random throwaway credentials, were not inserted in live tables and the restores were dropped. Page/navigation requests did not alter their restored record fingerprints. Live audit uses read-only consistent snapshots. No migration, table creation, dataset cleaning, verification-status change, algorithm change or production deployment occurred.

No credentials, passwords/hashes, session secrets, private account rows or protected backup contents are written into this documentation. JSON contains aggregate counts/checks and integrity digests only.
