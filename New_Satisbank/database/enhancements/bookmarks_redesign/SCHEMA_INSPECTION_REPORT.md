# Existing schema and migration decision

Completed 2026-11-28 (Asia/Taipei).

Both required persistence tables already exist. The actual inspected CREATE TABLE definitions are retained in [schema_inspection.json](schema_inspection.json).

sb_saved_banks: existing composite primary key (user_id, bank_id), user/canonical-bank foreign keys, created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP. No new timestamp was assigned to historical records.
sb_saved_comparisons: existing comparison ID/owner, two required and one optional bank FK, service FK, optional name, created_at/updated_at UTC DATETIME, generated canonical bank set/category key, unique (user_id, canonical_bank_set, category_key), distinct-bank CHECK and owner FK. Ordered bank_1/2/3 fields already store original order. No separate membership table is necessary.

**No migration is required, proposed or executed.** The already approved Comparison table is reused. No duplicate table, new server or service taxonomy was created. Read-only schema fingerprints remain exactly unchanged. This enhancement therefore needs no additional schema approval.
