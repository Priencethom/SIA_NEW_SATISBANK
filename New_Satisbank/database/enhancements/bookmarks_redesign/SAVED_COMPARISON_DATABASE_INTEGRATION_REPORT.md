# Saved comparison database integration

Completed 2026-11-28 (Asia/Taipei).

The already deployed sb_saved_comparisons table and comparison_store functions are reused. Save validates exactly two or three distinct canonical banks and the existing canonical service taxonomy, stores the original selected order and actual UTC creation date, and commits one atomic configuration INSERT. All Services remains NULL.

The generated bank-set/category uniqueness handles permutations and repeated concurrent saves. Duplicate saves now return the original ID without changing original order, name, creation date or updated date. This is the required behavior for this enhancement; older immutable Comparison documentation described updating order on duplicate saves and remains historical evidence, not the current contract.

Lists sort by created_at descending, not latest duplicate submission. Dates shown are creation dates. Current selection saved state is computed on Comparison loads; the existing Save button is locked while pending and becomes Comparison Saved only after server confirmation. Explicit Save is still required; browsing/comparing does not persist anything.

Deletion is ownership-filtered, transactional and removes only the configuration row. Existing FK/check/unique constraints are unchanged. There are zero live saved comparisons; all positive persistence tests use temporary accounts in disposable databases.

[Schema](SCHEMA_INSPECTION_REPORT.md), [functional results](validation/functional_results.json), [concurrency](validation/concurrency_results.json).
