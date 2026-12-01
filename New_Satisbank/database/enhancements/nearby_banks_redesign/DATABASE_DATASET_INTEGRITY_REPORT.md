# Database and dataset integrity

Completed 2026-11-28 (Asia/Taipei).

The original baseline and protected DPAPI backup were retained, not regenerated. Backup SHA-256 and decryption verification passed in the user context. Final live consistent-read fingerprints match every original table/view, normalized schema and record aggregate. No table, view, live record or schema was added/removed/changed.

Current preserved counts: users=7; user_preferences=2; sb_saved_banks=2; sb_saved_comparisons=0. Demo response/review collections remain 150/130 and are never a Nearby data source. All original datasets, bank logos, review archives and Phase 9 evidence files are byte-identical.

One pre-existing Recommendations server log received appended runtime output during the interrupted session. Its entire original byte prefix matches the baseline hash. The append is documented separately, not silently ignored or truncated. No historical report was rewritten.

[Final hashes/counts](validation/integrity_after.json), [original baseline](integrity_baseline.json), [append-only exception](validation/runtime_log_exceptions.json), [source audit](validation/source_audit.json). These are aggregate hashes and metadata, not database dumps.
