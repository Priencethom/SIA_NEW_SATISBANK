# Scoped Comparison rollback

Preserve later legitimate activity. Do not restore an old whole database over users/preferences/bookmarks or new saved comparisons.

1. Stop only the identified launcher for the intended local SatisBank checkout.
2. Verify the initial .local-backups/comparison_redesign/pre_redesign.dpapi checksum and decrypt in memory under the same Windows account. Do not print/export private SQL.
3. Review subsequent source changes before restoring the original three application files: modules.py, templates/2-comparison/comparison.html and static/css/2-comparison/comparison.css.
4. Remove the five new Comparison application files only if no later work depends on them: comparison_data.py, comparison_policy.py, comparison_store.py, static/css/2-comparison/bootstrap-grid.scoped.css and static/js/comparison.js.
5. Restart and verify the original Comparison behavior and existing modules.

For the approved new table, first disable the new routes and preserve any legitimate sb_saved_comparisons records securely. Obtain approval to discard/migrate them before using migrations/001_saved_comparisons.rollback.sql. Dropping the new table is not required for a source-only rollback and is not performed automatically.

The separately verified pre-deployment protected backup is .local-backups/comparison_redesign/pre_deployment.dpapi. It records the actual original DB immediately before the authorized new table. Do not rewrite earlier phase integrity baselines to include this table.

Leave header/sidebar, Dashboard, Bank Profile, authentication, onboarding, Phase 7 algorithm/configuration, original/cleaned datasets, bank logos, prior evidence/review packages and runtime logs intact.
