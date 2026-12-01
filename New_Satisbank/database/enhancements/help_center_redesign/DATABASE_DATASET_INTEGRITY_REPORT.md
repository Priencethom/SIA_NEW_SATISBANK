# Database, dataset and shared component preservation

[Fresh baseline](integrity_baseline.json), [final record/schema/source checks](validation/integrity_after.json), [header/sidebar DOM evidence](validation/header_sidebar_preservation.json), [exact file inventory](modified_file_inventory.csv).

Final integrity checks: 86 passed / 0 failed. DPAPI-protected .local-backups/help_center_redesign/pre_redesign.dpapi was captured before application changes and checksum/decryption verified in the original Windows user context; SQL/private backup contents are not exported.

All43 database record fingerprints/schema hashes match the baseline; no object added or removed. Existing counts remain7users,2preference records,2saved-bank rows,1legitimate saved comparison. Addresses/password hashes, research, banking identities/services/financial records, registry metadata and verification states are preserved. Operational/public releases and confirmed map locations remain empty; staged data is not promoted.

The fresh baseline covers1740original files. It detects exactly app.py, the existing Help template and existing Help CSS modified, plus only help_center_data.py and static/js/help_center.js added as application files. All other originals are unchanged. Runtime-log exception records are empty.

Header/sidebar/logo/layout sources and scripts are byte-identical. Before/after DOM/styles match after normalizing only the new requested page title/description; natural text wrapping and scrollbar width adaptation are permitted. Sidebar placement/navigation arrangement and notification/profile controls are unchanged.

Exact preservation includes Dashboard, Comparison, Analytics, Recommendations, Bank Profile, Nearby Banks, Bookmarks, Profile, the newly completed How It Works, auth/registration/onboarding, recommendation engine/config, all original/cleaned datasets, logos, Phase9 evidence and all earlier reports. app.py AST comparisons preserve the DB connection, index, logout and existing Help access condition/decorators.

Mutating account fixtures were confined to unique disposable protected-backup restores. Page/navigation operations did not modify their restored fingerprints; restores were dropped finally. Browser FAQ search/filter/accordion actions stay in memory; they neither submit a form nor fetch/write a FAQ/support database. Live verification is read-only. No schema migration, new database service or record/data reset was made.
