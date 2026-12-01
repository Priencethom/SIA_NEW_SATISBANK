# Database, dataset and application integrity

Completed 2026-11-28 (Asia/Taipei).

A fresh protected pre-change backup was created and checksum/decryption verified at .local-backups/bookmarks_redesign/pre_redesign.dpapi. The independent original [integrity_baseline.json](integrity_baseline.json) was not overwritten.

Final live record/schema fingerprints match every original object. No table, view, live relationship, account, preference, bank fact or schema changed. Aggregate preserved counts: users=7, user_preferences=2, saved banks=2, saved comparisons=0, canonical identities=49. These totals are audit aggregates, not the count shown to every account; the UI always counts the current owner only.

All datasets, original/cleaned files, logos, historical reports/review packages, Nearby enhancement artifacts and Phase 9 research remain byte-identical. Exactly fifteen existing application files and four new paths are enumerated in [modified_file_inventory.csv](modified_file_inventory.csv). No unexpected file-integrity exceptions were found; see [runtime_log_exceptions.json](validation/runtime_log_exceptions.json).

Unrelated route/auth function AST checks and exact hashes protect original behavior. App startup, onboarding, recommendation engine/config, shared templates/styles/scripts and module styles are unchanged. [106 actual integrity checks](validation/integrity_after.json) contain aggregate hashes/counts only, never private rows, session secrets, passwords or dumps.
