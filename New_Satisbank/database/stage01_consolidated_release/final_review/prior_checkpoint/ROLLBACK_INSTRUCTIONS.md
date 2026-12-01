# Stage 1 Rollback Instructions
**Proposal and tested isolated procedure. No live Stage 1 release exists to undo.**

## Before any approved release
Keep a fresh verified CurrentUser-DPAPI checkpoint and an isolated restore proof. Bind the exact manifest, genuine record decisions, script/source hashes and live baseline. Preserve prior Phase 9/10/10A checkpoints and histories.

Maintain a protected Stage 1 operation ledger containing table/key, before-image, after-image and actual decision references. No new audit table is required. The existing proposed code protects a fixture ledger for rehearsal; a live ledger must contain genuine approvals and must not be marked as a rehearsal.

## Transaction failure
A failure before commit must roll back the entire InnoDB transaction. No DDL or nontransactional application-table changes are proposed. Do not reset auto-increment sequences to reuse IDs.

## Owned-row rollback after commit
Acquire the same release/import lock and application-write barrier used for deployment. Verify the exact approved ledger/package. Compare current owned rows against the final after-images, including rows changed twice (for example classification and operating status).

Refuse rollback if an owned row was subsequently edited, or if later legitimate records depend on released parents/evidence. Do not delete those later records to force rollback. The isolated tests prove both refusal paths are atomic.

Reverse only Stage 1 operations in dependency order: rates; services/products/profiles; operational banks; newly owned source evidence/files; canonical status/classification and category preimages as appropriate to the actual ledger. The writer reverses its recorded operation order so shared source-file references are removed only after their owned users. Restore preimages only where the reviewed after-image still matches.

Recheck every FK, unrelated protected records, native view counts and original fingerprints after rollback. Preserve the release/rollback history and checkpoint; never rewrite earlier reports. A rolled-back ledger must not be treated as proof that its rows are still applied; stale owned-row checks must refuse replay.

## Phase 9 interaction
Category corrections touch typed rows originally imported or retained during Phase 9. Its historical ownership ledger stays unchanged, so a later Phase 9 staging rollback may correctly refuse edited/dependent rows. Undo the Stage 1 release safely first; do not call the Phase 9 import rollback as a shortcut for operational rollback.

## Full database recovery
A checkpoint restore may erase legitimate subsequent additions and is a separately controlled recovery decision. Never overwrite the live database automatically with an older full snapshot. Plan recovery around the current baseline, preserve later users/preferences/saves and seek explicit approval for a destructive restore.

No live rollback is enabled by the preparation scripts. Current rehearsal code restricts mutation and rollback to exact random Stage 1 test schemas; protected checkpoint restoration was tested there without changing live records.
