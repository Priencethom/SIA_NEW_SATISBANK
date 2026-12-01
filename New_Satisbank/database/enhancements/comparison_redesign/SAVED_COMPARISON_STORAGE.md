# Saved Comparison storage assessment and approval

Assessment: no existing comparison table or approved permanent storage mechanism was available. User preferences and bookmarks serve different purposes and were not repurposed. Browser-local storage is not used.

The user explicitly approved the tested one-table proposal. Nine isolated migration/constraint/rollback checks passed before approval. Exact SQL, consent text and post-deployment checks are retained.

Table: sb_saved_comparisons.
- Primary key: comparison_id.
- Ownership: user_id FK to users, used on every read/update/delete.
- Bank foreign keys: bank_1/bank_2 and optional bank_3.
- Category FK: nullable service_id.
- Optional comparison_name, maximum 100 characters.
- UTC created_at/updated_at.
- Generated canonical_bank_set and category_key.
- Unique ownership/set/category key, independent of bank order.
- Distinct-bank check.

A duplicate save atomically updates the display order/name and last-save timestamp while preserving the original creation timestamp. Thus equivalent sets do not create unnecessary duplicates and the latest requested order is preserved. Reopening stores no stale scores: it reads the current record, redirects to canonical selections and reruns current eligible services/research/recommendations.

A delete needs a visible confirmation step, CSRF and session ownership. Guessed foreign IDs return the same unavailable response as nonexistent IDs. Errors do not produce successful-save messages.

The migration is deployed only after final implementation validation and a fresh DPAPI-protected backup. Existing tables and records must match their fresh baseline afterward. The new table is a separately authorized schema delta; historical baselines are not rewritten.

Rollback must preserve legitimate saved-comparison rows. Disable the feature before any approved table removal; do not restore a historical full database over later account activity.
